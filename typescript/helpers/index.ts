import { AnonymousAuthenticationProvider, type RequestOption } from "@microsoft/kiota-abstractions";
import { FetchRequestAdapter, HeadersInspectionHandler, HeadersInspectionOptions, HttpClient } from "@microsoft/kiota-http-fetchlibrary";
import { createPlasmaClient, type PlasmaClient as GeneratedPlasmaClient } from "../generated/plasmaClient.js";
import type { ByExternalIdPutRequestBody, ByExternalIdPutResponse } from "../generated/v1/parts/byExternalId/index.js";
import type { PartsGetResponse_data, PartsRequestBuilderGetQueryParameters } from "../generated/v1/parts/index.js";
import type { TokenProvider } from "./auth.js";
import { apiFetch, serviceUrl } from "./http.js";

export { clientCredentials, deviceGrant } from "./auth.js";
export type { ClientCredentialsOptions, DeviceGrantOptions, DeviceVerification, TokenProvider } from "./auth.js";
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
): AsyncGenerator<T> {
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

export async function withEtag<T>(
  get: (config: { options: RequestOption[] }) => Promise<T>,
): Promise<{ value: T; etag: string | undefined }> {
  const inspection = new HeadersInspectionOptions({ inspectResponseHeaders: true });
  const value = await get({ options: [inspection] });
  return { value, etag: inspection.getResponseHeaders().tryGetValue("ETag")?.[0] };
}

export function ifMatch(etag: string): { headers: Record<string, string> } {
  return { headers: { "If-Match": etag } };
}

export class PlasmaClient {
  readonly v1: GeneratedPlasmaClient["v1"];

  constructor(options: PlasmaClientOptions) {
    const base = serviceUrl(options.baseUrl);
    const issuer = options.tokenIssuer === undefined ? base : serviceUrl(options.tokenIssuer);
    const fetcher = options.fetch ?? globalThis.fetch;
    const transport = apiFetch(base.origin, options.auth(issuer, fetcher), options.maxAttempts ?? 3, fetcher);
    const http = new HttpClient(transport, new HeadersInspectionHandler());
    const adapter = new FetchRequestAdapter(new AnonymousAuthenticationProvider(), undefined, undefined, http);
    adapter.baseUrl = base.href.replace(/\/$/u, "");
    this.v1 = createPlasmaClient(adapter).v1;
  }

  listParts(query: PartsRequestBuilderGetQueryParameters = {}): AsyncGenerator<PartsGetResponse_data> {
    const { cursor: initialCursor, ...filters } = query;
    return iteratePages((cursor) => this.v1.parts.get({ queryParameters: { ...filters, cursor } }), initialCursor);
  }

  upsertPart(
    externalId: string,
    body: ByExternalIdPutRequestBody,
    etag?: string,
  ): Promise<ByExternalIdPutResponse | undefined> {
    return this.v1.parts.byExternalId.put(body, {
      ...(etag === undefined ? {} : ifMatch(etag)),
      queryParameters: { externalId },
    });
  }
}
