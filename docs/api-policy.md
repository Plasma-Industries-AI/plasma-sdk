# Public API v1 policy and limits

## Compatibility and deprecation

Changes within `/v1` are additive. Plasma may add resources, optional fields, and error codes. Clients should ignore unknown response fields and handle unfamiliar error codes. Breaking changes require a new major API version.

When Plasma deprecates an API operation or version, responses include a `Deprecation` header with the deprecation date and a `Sunset` header with the planned retirement date. Plasma gives at least 12 months' notice before retirement and publishes migration guidance.

## Limits

| Limit | Behavior |
| --- | --- |
| Page size | `GET /v1/parts` defaults to 50 and accepts 1–200. `GET /v1/changes` defaults to 100 and accepts 1–1,000. For other endpoints, see the `limit` parameter in the [v1 spec](../spec/openapi.v1.json). |
| Request body | 1 MiB (1,048,576 bytes) by default. Creating an import job allows up to 16 MiB. |
| Request rate | Defaults to 600 requests per minute per principal and 3,000 per minute per organization. Both limits apply. Use `RateLimit-Limit` and `RateLimit-Remaining` to track the active budget and wait for `Retry-After` on a `429 rate_limited` response. |
| Idempotency | For operations that accept `Idempotency-Key`, send the original key with the same request when retrying within 24 hours. |
| Evidence links | Signed evidence links last up to 15 minutes and can expire earlier at the underlying media's retention deadline. Request a new link while the evidence remains available. |

For a failed API call, use the HTTP status and the response's stable `code` to decide how to handle it. Keep the `request_id` for support. Validation errors can also include field-level `violations`. The [error code reference](error-codes.md) is generated from the pinned v1 spec with `python3 generators/error-reference.py`.

OAuth token endpoint errors come from the issuer before the SDK calls the public API. For example, an issuer may return `invalid_client` for rejected credentials or `invalid_scope` for a scope it cannot grant. Device authorization can return `authorization_pending`, `slow_down`, or `expired_token`. The Python helper can raise `invalid_oauth_response` when required OAuth fields are malformed. If a public API response omits its code, the .NET helper uses the response's `error` field if present and falls back to `http_error`. Python and TypeScript can report a missing code.
