import { randomUUID } from "node:crypto";
import { setTimeout as wait } from "node:timers/promises";

export interface Violation {
  readonly path: string;
  readonly code: string;
  readonly message: string;
}

export interface ComponentViolation {
  readonly position: number;
  readonly component_part_id: string;
  readonly reason: "missing_or_cross_org" | "archived" | "self";
}

export class PlasmaApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
    readonly code?: string,
    readonly requestId?: string,
    readonly violations?: readonly Violation[],
    readonly positions?: readonly ComponentViolation[],
  ) {
    super(message);
    this.name = "PlasmaApiError";
  }
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

export async function readJson(response: Response): Promise<Record<string, unknown>> {
  try {
    const value: unknown = await response.json();
    return isRecord(value) ? value : {};
  } catch (error) {
    if (error instanceof SyntaxError) return {};
    throw error;
  }
}

export function text(value: unknown): string | undefined {
  return typeof value === "string" && value.length > 0 ? value : undefined;
}

function isViolation(value: unknown): value is Violation {
  return isRecord(value) && typeof value.path === "string" &&
    typeof value.code === "string" && typeof value.message === "string";
}

function isComponentViolation(value: unknown): value is ComponentViolation {
  return isRecord(value) && typeof value.position === "number" && Number.isSafeInteger(value.position) &&
    value.position > 0 && typeof value.component_part_id === "string" &&
    (value.reason === "missing_or_cross_org" || value.reason === "archived" || value.reason === "self");
}

export function serviceUrl(value: string): URL {
  const url = new URL(value);
  const localHttp = url.protocol === "http:" && ["localhost", "127.0.0.1", "[::1]"].includes(url.hostname);
  if ((url.protocol !== "https:" && !localHttp) || url.username || url.password || url.search || url.hash) {
    throw new TypeError("Use an HTTPS service URL or a loopback HTTP URL without credentials, query, or fragment");
  }
  return url;
}

export function retryAfterMs(value: string | null): number | undefined {
  const header = value?.trim();
  if (!header) return undefined;
  const delay = /^\d+$/u.test(header) ? Number(header) * 1_000
    : /^[A-Z]/iu.test(header) ? Date.parse(header) - Date.now() : NaN;
  return Number.isSafeInteger(delay) ? Math.max(delay, 0) : undefined;
}

async function waitForRetry(delay: number, signal: AbortSignal | undefined): Promise<void> {
  const maxTimerDelay = 2_147_483_647;
  while (delay > maxTimerDelay) {
    await wait(maxTimerDelay, undefined, { signal });
    delay -= maxTimerDelay;
  }
  await wait(delay, undefined, { signal });
}

const mutationMethods = new Set(["POST", "PUT", "PATCH", "DELETE"]);

export function apiFetch(
  origin: string,
  getToken: () => Promise<string>,
  maxAttempts: number,
  fetcher: typeof fetch,
): (url: string, init: RequestInit) => Promise<Response> {
  if (!Number.isSafeInteger(maxAttempts) || maxAttempts < 1) {
    throw new RangeError("maxAttempts must be a positive integer");
  }
  return async (url, init) => {
    if (new URL(url).origin !== origin) {
      throw new TypeError("Request URL must match the Plasma API origin");
    }
    const headers = new Headers(init.headers);
    if (mutationMethods.has(init.method?.toUpperCase() ?? "") && !headers.has("Idempotency-Key")) {
      headers.set("Idempotency-Key", randomUUID());
    }

    for (let attempt = 1; ; attempt += 1) {
      headers.set("Authorization", `Bearer ${await getToken()}`);
      const response = await fetcher(url, { ...init, headers, redirect: "manual" });
      if (response.ok) return response;

      const body = await readJson(response);
      const code = text(body.code);
      const { status } = response;
      const needsRetry = status === 429 || status >= 500 || (status === 409 && code === "revision_busy");
      if (!needsRetry || attempt === maxAttempts) {
        const violations = Array.isArray(body.violations) ? body.violations.filter(isViolation) : undefined;
        const positions = Array.isArray(body.positions) ? body.positions.filter(isComponentViolation) : undefined;
        throw new PlasmaApiError(status, text(body.error) ?? `Plasma API returned HTTP ${status}`, code,
          text(body.request_id) ?? response.headers.get("X-Request-Id") ?? undefined, violations, positions);
      }

      const ceiling = Math.min(100 * 2 ** (attempt - 1), 5_000);
      const retryAfter = status === 429 ? retryAfterMs(response.headers.get("Retry-After")) : undefined;
      await waitForRetry(retryAfter ?? ceiling * (0.5 + Math.random() / 2), init.signal ?? undefined);
    }
  };
}
