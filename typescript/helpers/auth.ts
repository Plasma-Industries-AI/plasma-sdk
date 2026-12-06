import { setTimeout as wait } from "node:timers/promises";
import { PlasmaApiError, readJson, text } from "./http.js";

export type TokenProvider = (issuer: URL, fetcher: typeof fetch) => () => Promise<string>;

interface OAuthClientOptions {
  readonly clientId: string;
  readonly scopes?: readonly string[];
}

export interface ClientCredentialsOptions extends OAuthClientOptions {
  readonly clientSecret: string;
}

export interface DeviceVerification {
  readonly userCode: string;
  readonly verificationUri: string;
  readonly verificationUriComplete?: string;
}

export interface DeviceGrantOptions extends OAuthClientOptions {
  readonly onDeviceCode: (verification: DeviceVerification) => void | Promise<void>;
}

interface AccessToken {
  readonly value: string;
  readonly refreshAt: number;
  readonly refreshToken?: string;
}

function requiredText(value: unknown, field: string): string {
  const result = text(value);
  if (!result) throw new TypeError(`OAuth response is missing ${field}`);
  return result;
}

function seconds(value: unknown, field: string): number {
  if (typeof value !== "number" || !Number.isSafeInteger(value) || value <= 0 || value * 1_000 > 2_147_483_647) {
    throw new TypeError(`OAuth response has an invalid ${field}`);
  }
  return value * 1_000;
}

function parseToken(body: Record<string, unknown>): AccessToken {
  const lifetime = seconds(body.expires_in, "expires_in");
  if (text(body.token_type)?.toLowerCase() !== "bearer") {
    throw new TypeError("OAuth response must contain a Bearer token");
  }
  return {
    value: requiredText(body.access_token, "access_token"),
    refreshAt: Date.now() + lifetime - Math.min(lifetime / 10, 30_000),
    refreshToken: text(body.refresh_token),
  };
}

async function oauthPost(
  fetcher: typeof fetch,
  issuer: URL,
  endpoint: string,
  fields: Record<string, string>,
): Promise<Record<string, unknown>> {
  const url = issuer.href.replace(/\/$/u, "") + endpoint;
  const response = await fetcher(url, { method: "POST", body: new URLSearchParams(fields), redirect: "manual" });
  const body = await readJson(response);
  if (!response.ok) {
    const code = text(body.error);
    throw new PlasmaApiError(response.status, text(body.error_description) ?? code ?? `OAuth returned HTTP ${response.status}`,
      code, response.headers.get("X-Request-Id") ?? undefined);
  }
  return body;
}

function cacheToken(acquire: () => Promise<AccessToken>): () => Promise<string> {
  let token: AccessToken | undefined;
  let pending: Promise<AccessToken> | undefined;
  return async () => {
    if (token && Date.now() < token.refreshAt) return token.value;
    pending ??= acquire()
      .then((result) => (token = result))
      .finally(() => { pending = undefined; });
    return (await pending).value;
  };
}

function clientFields(options: OAuthClientOptions): Record<string, string> {
  const scope = options.scopes?.join(" ");
  return { client_id: options.clientId, ...(scope ? { scope } : {}) };
}

export function clientCredentials(options: ClientCredentialsOptions): TokenProvider {
  return (issuer, fetcher) => cacheToken(async () => parseToken(await oauthPost(fetcher, issuer, "/oauth/token", {
    ...clientFields(options), client_secret: options.clientSecret, grant_type: "client_credentials",
  })));
}

const deviceCodeGrant = "urn:ietf:params:oauth:grant-type:device_code";

async function authorizeDevice(options: DeviceGrantOptions, issuer: URL, fetcher: typeof fetch): Promise<AccessToken> {
  const body = await oauthPost(fetcher, issuer, "/oauth/device_authorization", clientFields(options));
  const deviceCode = requiredText(body.device_code, "device_code");
  let interval = body.interval === undefined ? 5_000 : seconds(body.interval, "interval");
  const deadline = Date.now() + seconds(body.expires_in, "expires_in");
  await options.onDeviceCode({
    userCode: requiredText(body.user_code, "user_code"),
    verificationUri: requiredText(body.verification_uri, "verification_uri"),
    verificationUriComplete: text(body.verification_uri_complete),
  });

  let remaining = deadline - Date.now();
  while (remaining > interval) {
    await wait(interval);
    if (Date.now() >= deadline) break;
    try {
      return parseToken(await oauthPost(fetcher, issuer, "/oauth/token", {
        grant_type: deviceCodeGrant, client_id: options.clientId, device_code: deviceCode,
      }));
    } catch (error) {
      if (!(error instanceof PlasmaApiError)) throw error;
      if (error.code === "slow_down") interval += 5_000;
      else if (error.code !== "authorization_pending") throw error;
    }
    remaining = deadline - Date.now();
  }
  throw new PlasmaApiError(400, "The device code expired before authorization", "expired_token");
}

export function deviceGrant(options: DeviceGrantOptions): TokenProvider {
  return (issuer, fetcher) => {
    let refreshToken: string | undefined;
    return cacheToken(async () => {
      const previousRefresh = refreshToken;
      refreshToken = undefined;
      const token = previousRefresh
        ? parseToken(await oauthPost(fetcher, issuer, "/oauth/token", {
          grant_type: "refresh_token", client_id: options.clientId, refresh_token: previousRefresh,
        }))
        : await authorizeDevice(options, issuer, fetcher);
      refreshToken = token.refreshToken;
      return token;
    });
  };
}
