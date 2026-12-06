import { AnonymousAuthenticationProvider, type RequestConfiguration, type RequestOption } from "@microsoft/kiota-abstractions";
import { FetchRequestAdapter, HeadersInspectionHandler, HeadersInspectionOptions, HttpClient } from "@microsoft/kiota-http-fetchlibrary";
import { createPlasmaClient, type PlasmaClient as GeneratedPlasmaClient } from "../generated/plasmaClient.js";
import type { ByExternalIdPutRequestBody, ByExternalIdPutResponse } from "../generated/v1/parts/byExternalId/index.js";
import type { PartsGetResponse_data, PartsRequestBuilderGetQueryParameters } from "../generated/v1/parts/index.js";
import type { TokenProvider } from "./auth.js";
import { apiFetch, serviceUrl, stripTrailingSlash } from "./http.js";

export { clientCredentials, deviceGrant } from "./auth.js";
export type { ClientCredentialsOptions, DeviceGrantOptions, DeviceVerification, TokenProvider, TokenSession } from "./auth.js";
export { PlasmaApiError } from "./http.js";
export type { ComponentViolation, Violation } from "./http.js";

export interface PlasmaClientOptions {
  readonly baseUrl: string;
  readonly tokenIssuer?: string;
  readonly auth: TokenProvider;
  readonly maxAttempts?: number;
  readonly fetch?: typeof fetch;
}

export interface Page<T> {
  readonly data?: readonly T[] | null;
  readonly nextCursor?: string | null;
  readonly hasMore?: boolean | null;
}

export async function* iteratePages<T>(
  getPage: (cursor: string | undefined) => Promise<Page<T> | undefined>,
  cursor?: string,
): AsyncGenerator<T, void, undefined> {
  const seen = new Set<string>();
  if (cursor !== undefined) seen.add(cursor);
  for (;;) {
    const page = await getPage(cursor);
    if (!page) return;
    yield* page.data ?? [];
    if (page.hasMore === false || (!page.hasMore && !page.nextCursor)) return;
    const next = page.nextCursor;
    if (!next || seen.has(next)) throw new Error("Plasma API returned a missing or repeated continuation cursor");
    seen.add(next);
    cursor = next;
  }
}

export interface Versioned<T> {
  readonly value: T;
  readonly etag: string | undefined;
}

export async function withEtag<T>(
  get: (config: { options: RequestOption[] }) => Promise<T>,
): Promise<Versioned<T>> {
  const inspection = new HeadersInspectionOptions({ inspectResponseHeaders: true });
  const value = await get({ options: [inspection] });
  return { value, etag: inspection.getResponseHeaders().tryGetValue("ETag")?.[0] };
}

export function ifMatch(etag: string): { headers: Record<string, string> } {
  return { headers: { "If-Match": etag } };
}

export interface UpsertPartOptions extends Pick<RequestConfiguration<object>, "headers" | "options"> {
  readonly signal?: AbortSignal;
}

class RequestAbort implements RequestOption {
  static readonly key = "PlasmaRequestAbort";
  constructor(readonly signal: AbortSignal) {}
  getKey(): string { return RequestAbort.key; }
}

export class PlasmaClient {
  readonly v1: GeneratedPlasmaClient["v1"];

  constructor(options: PlasmaClientOptions) {
    const base = serviceUrl(options.baseUrl);
    const issuer = options.tokenIssuer === undefined ? base : serviceUrl(options.tokenIssuer);
    const fetcher = options.fetch ?? globalThis.fetch;
    const transport = apiFetch(base.origin, options.auth(issuer, fetcher), options.maxAttempts ?? 4, fetcher);
    const http = new HttpClient(undefined, new HeadersInspectionHandler(), {
      next: undefined,
      execute(url, init, requestOptions) {
        const abort = requestOptions?.[RequestAbort.key];
        return transport(url, abort instanceof RequestAbort ? { ...init, signal: abort.signal } : init);
      },
    });
    const adapter = new FetchRequestAdapter(new AnonymousAuthenticationProvider(), undefined, undefined, http);
    adapter.baseUrl = stripTrailingSlash(base);
    this.v1 = createPlasmaClient(adapter).v1;
  }

  listParts(query: PartsRequestBuilderGetQueryParameters = {}): AsyncGenerator<PartsGetResponse_data, void, undefined> {
    const { cursor: initialCursor, ...filters } = query;
    return iteratePages((cursor) => this.v1.parts.get({ queryParameters: { ...filters, cursor } }), initialCursor);
  }

  upsertPart(
    externalId: string,
    body: ByExternalIdPutRequestBody,
    etag?: string,
    config: UpsertPartOptions = {},
  ): Promise<Versioned<ByExternalIdPutResponse | undefined>> {
    const headers = Object.fromEntries(Object.entries(config.headers ?? {}).filter(([name]) => name.toLowerCase() !== "if-match"));
    const requestOptions = [...(config.options ?? [])];
    if (config.signal) requestOptions.push(new RequestAbort(config.signal));
    return withEtag(({ options }) => this.v1.parts.byExternalId.put(body, {
      headers: { ...headers, ...(etag === undefined ? {} : ifMatch(etag).headers) },
      options: [...requestOptions, ...options], queryParameters: { externalId },
    }));
  }
}
