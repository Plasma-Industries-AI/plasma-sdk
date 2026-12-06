import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import { setTimeout as wait } from "node:timers/promises";
import { afterEach, expect, it, vi } from "vitest";
import { clientCredentials, deviceGrant, iteratePages, PlasmaApiError, PlasmaClient, withEtag } from "../helpers/index.js";
import { apiFetch } from "../helpers/http.js";

vi.mock("node:timers/promises", async (importOriginal) => ({
  ...await importOriginal<typeof import("node:timers/promises")>(),
  setTimeout: vi.fn(async () => undefined),
}));

type Handler = (request: IncomingMessage, response: ServerResponse, body: string) => void;
const closeServers: (() => Promise<void>)[] = [];
const fixtureTime = Date.parse("2026-12-06T19:00:00Z");
const partId = "c6db5372-91da-4ee3-bd07-c5f117d540a8";

afterEach(async () => {
  vi.restoreAllMocks();
  vi.clearAllMocks();
  await Promise.all(closeServers.splice(0).map((close) => close()));
});

async function serve(handler: Handler): Promise<string> {
  const server = createServer(async (request, response) => {
    try {
      request.setEncoding("utf8");
      let body = "";
      for await (const chunk of request) body += chunk;
      handler(request, response, body);
    } catch (error) {
      json(response, 599, { error: String(error) });
    }
  });
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  const address = server.address();
  if (!address || typeof address === "string") throw new Error("Expected a TCP address");
  closeServers.push(() => new Promise<void>((resolve, reject) => {
    server.close((error) => error ? reject(error) : resolve());
    server.closeAllConnections();
  }));
  return `http://127.0.0.1:${address.port}`;
}

function json(response: ServerResponse, status: number, body: Record<string, unknown>, headers: Record<string, string> = {}): void {
  response.writeHead(status, { "content-type": "application/json", ...headers });
  response.end(JSON.stringify(body));
}

function serviceAuth(): ReturnType<typeof clientCredentials> {
  return clientCredentials({ clientId: "mes-client", clientSecret: "fixture secret", scopes: ["parts:read", "parts:write"] });
}

it("uses the configured issuer, coalesces token acquisitions, and traverses parts with the original filter", async () => {
  const clock = vi.spyOn(Date, "now").mockReturnValue(fixtureTime);
  const grants: URLSearchParams[] = [];
  const issuer = await serve((request, response, body) => {
    if (request.url !== "/oauth/token") return json(response, 404, {});
    grants.push(new URLSearchParams(body));
    json(response, 200, { access_token: `access-${grants.length}`, token_type: "Bearer", expires_in: 60 });
  });
  const received: [string | undefined, string | null, string | null][] = [];
  const baseUrl = await serve((request, response) => {
    const query = new URL(request.url ?? "", "http://localhost").searchParams;
    const cursor = query.get("cursor");
    received.push([request.headers.authorization, query.get("part_number"), cursor]);
    json(response, 200, cursor === null
      ? { data: [], next_cursor: "cursor/+=", has_more: true }
      : { data: [{ id: partId, part_number: "P-1" }], next_cursor: null, has_more: false });
  });
  const client = new PlasmaClient({ baseUrl, tokenIssuer: issuer, auth: serviceAuth() });
  const list = () => Array.fromAsync(client.listParts({ partNumber: "P-1" }));
  const pages = await Promise.all([list(), list()]);
  expect(pages).toEqual([[expect.objectContaining({ partNumber: "P-1" })], [expect.objectContaining({ partNumber: "P-1" })]]);
  expect(grants.map((form) => Object.fromEntries(form))).toEqual([{
    grant_type: "client_credentials", client_id: "mes-client", client_secret: "fixture secret", scope: "parts:read parts:write",
  }]);
  expect(received).toEqual(expect.arrayContaining([
    ["Bearer access-1", "P-1", null], ["Bearer access-1", "P-1", "cursor/+="],
  ]));
  expect(received).toHaveLength(4);

  clock.mockReturnValue(fixtureTime + 61_000);
  await list();
  expect(grants).toHaveLength(2);
  expect(received.at(-1)?.[0]).toBe("Bearer access-2");
});

it("carries the exact ETag into an upsert and keeps the same key and body through supported retries", async () => {
  const etag = '"2026-12-02T13:25:00.123456Z"';
  const writes: [string | undefined, string | string[] | undefined, string][] = [];
  const createHeaders: (string | undefined)[] = [];
  const baseUrl = await serve((request, response, body) => {
    if (request.url === "/oauth/token") return json(response, 200, { access_token: "access", token_type: "Bearer", expires_in: 60 });
    if (request.url === `/v1/parts/${partId}`) return json(response, 200, { id: partId }, { etag });
    if (request.method !== "PUT") return json(response, 404, {});
    if (request.url === "/v1/parts/by-external-id?external_id=source%2F2") {
      createHeaders.push(request.headers["if-match"]);
      return json(response, 201, { id: partId }, { etag });
    }
    if (request.url !== "/v1/parts/by-external-id?external_id=source%2F1") return json(response, 404, {});
    writes.push([request.headers["if-match"], request.headers["idempotency-key"], body]);
    switch (writes.length) {
      case 1: return json(response, 429, { code: "rate_limited" }, { "Retry-After": "1" });
      case 2: return json(response, 503, { code: "unavailable" });
      case 3: return json(response, 409, { code: "revision_busy" });
      default: return json(response, 200, { id: partId }, { etag });
    }
  });
  const client = new PlasmaClient({ baseUrl, auth: serviceAuth(), maxAttempts: 4 });
  const read = await withEtag((config) => client.v1.parts.byId(partId).get(config));
  expect(read).toMatchObject({ etag, value: { id: partId } });
  if (!read.etag) throw new Error("Expected an ETag");
  expect(await client.upsertPart("source/1", { name: "Part" }, read.etag)).toMatchObject({ value: { id: partId } });
  expect(wait).toHaveBeenNthCalledWith(1, 1_000, undefined, { signal: undefined });
  expect(writes).toHaveLength(4);
  const key = writes[0]?.[1];
  expect(key).toMatch(/^[\da-f-]{36}$/iu);
  for (const [ifMatchHeader, attemptKey, body] of writes) {
    expect(ifMatchHeader).toBe(etag);
    expect(attemptKey).toBe(key);
    expect(JSON.parse(body)).toEqual({ name: "Part" });
  }
  await client.v1.parts.byExternalId.put({ name: "Part" }, {
    headers: { "If-Match": etag, "Idempotency-Key": "supplied-key" },
    queryParameters: { externalId: "source/1" },
  });
  await client.upsertPart("source/1", { name: "Part" }, etag);
  expect(writes[4]?.[1]).toBe("supplied-key");
  expect(writes[5]?.[1]).not.toBe(key);
  await expect(client.upsertPart("source/2", { name: "New part" })).resolves.toMatchObject({ value: { id: partId } });
  expect(createHeaders).toEqual([undefined]);
});

it.each([400, 401, 403, 404, 409, 412, 422, 428])("returns a typed error without retrying HTTP %i", async (status) => {
  let requests = 0;
  const violation = { path: "name", code: "required", message: "Required" };
  const positions = status === 422 ? [{ position: 1, component_part_id: partId, reason: "archived" }] : undefined;
  const baseUrl = await serve((request, response) => {
    if (request.url === "/oauth/token") return json(response, 200, { access_token: "access", token_type: "Bearer", expires_in: 60 });
    requests += 1;
    const headers = { "X-Request-Id": "header-id", "WWW-Authenticate": 'Bearer claims="unexpected"' };
    json(response, status, { code: "rejected", error: "Rejected", request_id: "body-id", violations: [violation], positions }, headers);
  });
  const client = new PlasmaClient({ baseUrl, auth: serviceAuth() });
  const result = client.v1.parts.get();
  await expect(result).rejects.toBeInstanceOf(PlasmaApiError);
  await expect(result).rejects.toMatchObject({
    status, code: "rejected", message: "Rejected", requestId: "body-id", violations: [violation], positions,
  });
  expect(requests).toBe(1);
});

it("bounds retries and preserves the request header when the error body is not JSON", async () => {
  let requests = 0;
  const baseUrl = await serve((request, response) => {
    if (request.url === "/oauth/token") return json(response, 200, { access_token: "access", token_type: "Bearer", expires_in: 60 });
    requests += 1;
    response.writeHead(502, { "content-type": "text/plain", "x-request-id": "upstream" }).end("Bad gateway");
  });
  const client = new PlasmaClient({ baseUrl, auth: serviceAuth(), maxAttempts: 2 });
  await expect(client.v1.parts.get()).rejects.toMatchObject({ status: 502, requestId: "upstream" });
  expect(requests).toBe(2);
});

it("rejects a missing or repeated cursor on a continuing page", async () => {
  await expect(Array.fromAsync(iteratePages(async () => ({ data: [], hasMore: true })))).rejects.toThrow(/cursor/iu);
  await expect(Array.fromAsync(iteratePages(async () => ({ data: [], hasMore: true, nextCursor: "repeat" })))).rejects.toThrow(/cursor/iu);
});

it("authorizes a device and uses each rotated refresh token once across concurrent calls", async () => {
  const clock = vi.spyOn(Date, "now").mockReturnValue(fixtureTime);
  const forms: Record<string, string>[] = [];
  const received: (string | undefined)[] = [];
  const baseUrl = await serve((request, response, body) => {
    if (request.url === "/oauth/device_authorization") {
      forms.push(Object.fromEntries(new URLSearchParams(body)));
      return json(response, 200, {
        device_code: "device", user_code: "ABCDEFGH", verification_uri: "https://example.test/verify",
        verification_uri_complete: "https://example.test/verify?code=ABCDEFGH", interval: 1, expires_in: 30,
      });
    }
    if (request.url === "/oauth/token") {
      const form = Object.fromEntries(new URLSearchParams(body));
      forms.push(form);
      if (forms.length === 2) return json(response, 400, { error: "authorization_pending" });
      if (forms.length === 3) return json(response, 400, { error: "slow_down" });
      return json(response, 200, {
        access_token: `access-${forms.length}`, token_type: "Bearer",
        expires_in: 60, refresh_token: `refresh-${forms.length}`,
      });
    }
    received.push(request.headers.authorization);
    json(response, 200, { data: [], next_cursor: null, has_more: false });
  });
  const authorize = vi.fn();
  const client = new PlasmaClient({ baseUrl, auth: deviceGrant({
    clientId: "public-client", scopes: ["parts:read"], onDeviceCode: authorize,
  }) });
  const list = () => client.v1.parts.get();
  await Promise.all([list(), list()]);
  expect(authorize).toHaveBeenCalledExactlyOnceWith({
    userCode: "ABCDEFGH", verificationUri: "https://example.test/verify",
    verificationUriComplete: "https://example.test/verify?code=ABCDEFGH",
  });
  expect(vi.mocked(wait).mock.calls.map(([delay]) => delay)).toEqual([1_000, 1_000, 6_000]);
  clock.mockReturnValue(fixtureTime + 61_000);
  await Promise.all([list(), list()]);
  clock.mockReturnValue(fixtureTime + 122_000);
  await list();

  const poll = {
    grant_type: "urn:ietf:params:oauth:grant-type:device_code", client_id: "public-client", device_code: "device",
  };
  expect(forms).toEqual([
    { client_id: "public-client", scope: "parts:read" }, poll, poll, poll,
    { grant_type: "refresh_token", client_id: "public-client", refresh_token: "refresh-4" },
    { grant_type: "refresh_token", client_id: "public-client", refresh_token: "refresh-5" },
  ]);
  expect(received).toEqual(["Bearer access-4", "Bearer access-4", "Bearer access-5", "Bearer access-5", "Bearer access-6"]);
});

it("refuses API and token redirects without forwarding credentials", async () => {
  let redirected = 0;
  const otherOrigin = await serve((_request, response) => {
    redirected += 1;
    json(response, 200, {});
  });
  const baseUrl = await serve((request, response) => {
    if (request.url === "/oauth/token") return json(response, 200, { access_token: "access", token_type: "Bearer", expires_in: 60 });
    response.writeHead(307, { location: otherOrigin }).end();
  });
  const issuer = await serve((_request, response) => response.writeHead(307, { location: otherOrigin }).end());
  await expect(new PlasmaClient({ baseUrl, auth: serviceAuth() }).v1.parts.get()).rejects.toMatchObject({ status: 307 });
  await expect(new PlasmaClient({ baseUrl, tokenIssuer: issuer, auth: serviceAuth() }).v1.parts.get())
    .rejects.toMatchObject({ status: 307 });
  expect(redirected).toBe(0);
});

it("interprets an HTTP-date Retry-After relative to the current time", async () => {
  vi.spyOn(Date, "now").mockReturnValue(fixtureTime);
  const retryAt = new Date(fixtureTime + 4_000).toUTCString();
  let requests = 0;
  const baseUrl = await serve((request, response) => {
    if (request.url === "/oauth/token") return json(response, 200, { access_token: "access", token_type: "Bearer", expires_in: 60 });
    requests += 1;
    if (requests === 1) return json(response, 429, { code: "rate_limited" }, { "Retry-After": retryAt });
    json(response, 200, { data: [], next_cursor: null, has_more: false });
  });
  const client = new PlasmaClient({ baseUrl, auth: serviceAuth() });
  await client.v1.parts.get();
  expect(wait).toHaveBeenCalledExactlyOnceWith(4_000, undefined, { signal: undefined });
  expect(requests).toBe(2);
});

async function expiredDeviceFixture(handleRefresh: (response: ServerResponse, attempt: number) => void) {
  const clock = vi.spyOn(Date, "now").mockReturnValue(fixtureTime);
  const authorize = vi.fn();
  const refreshTokens: string[] = [];
  let deviceCodes = 0;
  const baseUrl = await serve((request, response, body) => {
    if (request.url === "/oauth/device_authorization") {
      deviceCodes += 1;
      return json(response, 200, {
        device_code: `device-${deviceCodes}`, user_code: "ABCDEFGH", verification_uri: "https://example.test/verify",
        interval: 1, expires_in: 30,
      });
    }
    if (request.url === "/oauth/token") {
      const form = new URLSearchParams(body);
      const refreshToken = form.get("refresh_token");
      if (refreshToken) {
        refreshTokens.push(refreshToken);
        return handleRefresh(response, refreshTokens.length);
      }
      return json(response, 200, {
        access_token: `device-access-${deviceCodes}`, token_type: "Bearer", expires_in: 60, refresh_token: `refresh-${deviceCodes}`,
      });
    }
    json(response, 200, { data: [], next_cursor: null, has_more: false });
  });
  const client = new PlasmaClient({ baseUrl, auth: deviceGrant({ clientId: "public-client", onDeviceCode: authorize }) });
  await client.v1.parts.get();
  clock.mockReturnValue(fixtureTime + 61_000);
  return {
    client, clock, authorize, refreshTokens,
    expectRefreshTokenRetained() {
      expect(refreshTokens).toEqual(["refresh-1", "refresh-1"]);
      expect(authorize).toHaveBeenCalledTimes(1);
    },
  };
}

it("reuses a device refresh token when the issuer does not rotate it", async () => {
  const { client, clock, expectRefreshTokenRetained } = await expiredDeviceFixture((response) => {
    json(response, 200, { access_token: "renewed", token_type: "Bearer", expires_in: 60 });
  });
  await client.v1.parts.get();
  clock.mockReturnValue(fixtureTime + 122_000);
  await client.v1.parts.get();
  expectRefreshTokenRetained();
});

it("keeps the device refresh token after a temporary token endpoint failure", async () => {
  const { client, expectRefreshTokenRetained } = await expiredDeviceFixture((response, attempt) => {
    if (attempt === 1) return json(response, 503, { error: "temporarily_unavailable" });
    json(response, 200, { access_token: "renewed", token_type: "Bearer", expires_in: 60, refresh_token: "rotated" });
  });
  await expect(client.v1.parts.get()).rejects.toMatchObject({ status: 503 });
  await client.v1.parts.get();
  expectRefreshTokenRetained();
});

it("reauthorizes within the same acquisition when a refresh grant is invalid", async () => {
  const { client, authorize, refreshTokens } = await expiredDeviceFixture((response) => {
    json(response, 400, { error: "invalid_grant" });
  });
  await expect(client.v1.parts.get()).resolves.toMatchObject({ hasMore: false });
  expect(refreshTokens).toEqual(["refresh-1"]);
  expect(authorize).toHaveBeenCalledTimes(2);
});

it("preserves new BOM reason values and drops malformed positions", async () => {
  const position = { position: 3, component_part_id: partId, reason: "future_reason" };
  const baseUrl = await serve((request, response) => {
    if (request.url === "/oauth/token") return json(response, 200, { access_token: "access", token_type: "Bearer", expires_in: 60 });
    json(response, 422, { code: "invalid_component", positions: [position, { ...position, position: 0 }, { position: 2 }] });
  });
  const client = new PlasmaClient({ baseUrl, auth: serviceAuth() });
  await expect(client.v1.parts.get()).rejects.toMatchObject({ positions: [position] });
});

it("returns versioned upserts and preserves write options without sending If-Match on create", async () => {
  const writes: [string | undefined, string | string[] | undefined][] = [];
  const baseUrl = await serve((request, response) => {
    if (request.url === "/oauth/token") return json(response, 200, { access_token: "access", token_type: "Bearer", expires_in: 60 });
    writes.push([request.headers["if-match"], request.headers["idempotency-key"]]);
    const version = writes.length;
    json(response, version === 1 ? 201 : 200, { id: partId }, { ETag: `"v${version}"` });
  });
  const client = new PlasmaClient({ baseUrl, auth: serviceAuth() });
  const created = await client.upsertPart("external-id", { name: "Created" }, undefined, {
    headers: { "if-match": '"ignored"', "Idempotency-Key": "create-key" },
  });
  expect(created).toMatchObject({ value: { id: partId }, etag: '"v1"' });
  const updated = await client.upsertPart("external-id", { name: "Updated" }, created?.etag, {
    headers: { "if-match": '"different"', "Idempotency-Key": "update-key" },
  });
  expect(updated).toMatchObject({ value: { id: partId }, etag: '"v2"' });
  const signal = AbortSignal.abort();
  await expect(client.upsertPart("external-id", { name: "Cancelled" }, updated?.etag, { signal })).rejects.toMatchObject({ name: "AbortError" });
  expect(writes).toEqual([[undefined, "create-key"], ['"v1"', "update-key"]]);
});

it("defaults to four attempts and honors Retry-After on service errors", async () => {
  let requests = 0;
  const baseUrl = await serve((request, response) => {
    if (request.url === "/oauth/token") return json(response, 200, { access_token: "access", token_type: "Bearer", expires_in: 60 });
    requests += 1;
    json(response, 503, {}, { "Retry-After": "2" });
  });
  const client = new PlasmaClient({ baseUrl, auth: serviceAuth() });
  await expect(client.v1.parts.get()).rejects.toMatchObject({ status: 503 });
  expect(vi.mocked(wait).mock.calls.map(([delay]) => delay)).toEqual([2_000, 2_000, 2_000]);
  expect(requests).toBe(4);
});

it("accepts loopback HTTP and rejects cleartext API and token issuer URLs outside loopback", async () => {
  const fetcher = vi.fn<typeof fetch>();
  const auth = serviceAuth();
  expect(() => new PlasmaClient({ baseUrl: "http://api.example.test", auth, fetch: fetcher })).toThrow(TypeError);
  expect(() => new PlasmaClient({
    baseUrl: "http://127.0.0.1", tokenIssuer: "http://issuer.example.test", auth, fetch: fetcher,
  })).toThrow(TypeError);
  expect(() => new PlasmaClient({ baseUrl: "http://127.0.0.1", auth, fetch: fetcher })).not.toThrow();
  expect(fetcher).not.toHaveBeenCalled();
});

it("rejects a foreign loopback origin before requesting a token or sending HTTP", async () => {
  let requests = 0;
  const other = await serve((_request, response) => {
    requests += 1;
    json(response, 200, {});
  });
  const base = await serve((_request, response) => json(response, 200, {}));
  const token = vi.fn(async () => "local-test-placeholder");
  const transport = apiFetch(base, token, 1, fetch);
  await expect(transport(new URL("/v1/parts", other).href, { method: "GET" })).rejects.toThrow(/origin/u);
  expect(token).not.toHaveBeenCalled();
  expect(requests).toBe(0);
});

it("reports terminal device authorization errors after exactly one poll", async () => {
  let polls = 0;
  const issuer = await serve((request, response) => {
    if (request.url === "/oauth/device_authorization") {
      return json(response, 200, {
        device_code: "device", user_code: "ABCDEFGH", verification_uri: "https://example.test/verify",
        interval: 1, expires_in: 30,
      });
    }
    polls += 1;
    if (polls === 1) return json(response, 400, { error: "access_denied" });
    json(response, 200, { access_token: "unexpected", token_type: "Bearer", expires_in: 60 });
  });
  const auth = deviceGrant({ clientId: "public-client", onDeviceCode: vi.fn() });
  const client = new PlasmaClient({ baseUrl: issuer, auth });
  await expect(client.v1.parts.get()).rejects.toMatchObject({ status: 400, code: "access_denied" });
  expect(polls).toBe(1);
});

async function tokenRotationFixture(onParts: (response: ServerResponse, authorization: string | undefined) => void) {
  let tokenCalls = 0;
  const seen: (string | undefined)[] = [];
  const baseUrl = await serve((request, response) => {
    if (request.url === "/oauth/token") {
      tokenCalls += 1;
      return json(response, 200, { access_token: `token-${tokenCalls}`, token_type: "Bearer", expires_in: 60 });
    }
    const authorization = request.headers.authorization;
    seen.push(authorization);
    onParts(response, authorization);
  });
  return {
    client: new PlasmaClient({ baseUrl, auth: serviceAuth() }),
    seen,
    get tokenCalls() { return tokenCalls; },
  };
}

it("invalidates a rejected access token for the next call without retrying the 401", async () => {
  const fixture = await tokenRotationFixture((response, authorization) => {
    if (authorization === "Bearer token-1") {
      return json(response, 401, { code: "invalid_token", error: "Revoked token" });
    }
    json(response, 200, { data: [], next_cursor: null, has_more: false });
  });
  await expect(fixture.client.v1.parts.get()).rejects.toMatchObject({ status: 401, code: "invalid_token" });
  expect(fixture.seen).toEqual(["Bearer token-1"]);
  expect(fixture.tokenCalls).toBe(1);
  await expect(fixture.client.v1.parts.get()).resolves.toMatchObject({ hasMore: false });
  expect(fixture.seen).toEqual(["Bearer token-1", "Bearer token-2"]);
  expect(fixture.tokenCalls).toBe(2);
});

it("keeps a newer access token when a concurrent request returns a late 401 for its predecessor", async () => {
  const clock = vi.spyOn(Date, "now").mockReturnValue(fixtureTime);
  const firstRequest = Promise.withResolvers<ServerResponse>();
  const fixture = await tokenRotationFixture((response, authorization) => {
    if (authorization === "Bearer token-1") return firstRequest.resolve(response);
    json(response, 200, { data: [], next_cursor: null, has_more: false });
  });
  const rejected = expect(fixture.client.v1.parts.get()).rejects.toMatchObject({ status: 401 });
  const pendingResponse = await firstRequest.promise;
  clock.mockReturnValue(fixtureTime + 61_000);
  await expect(fixture.client.v1.parts.get()).resolves.toMatchObject({ hasMore: false });
  json(pendingResponse, 401, { code: "invalid_token" });
  await rejected;
  await expect(fixture.client.v1.parts.get()).resolves.toMatchObject({ hasMore: false });
  expect(fixture.tokenCalls).toBe(2);
  expect(fixture.seen).toEqual(["Bearer token-1", "Bearer token-2", "Bearer token-2"]);
});
