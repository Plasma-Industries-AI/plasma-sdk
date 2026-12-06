# Plasma .NET SDK

Follow the [sandbox quickstart](../../docs/quickstart.md) to run the sample.

The create example assumes a new external ID. To update an existing part, read it with `GetPartAsync(partId)` and pass the returned version to `UpdatePartAsync` or `UpsertPartAsync` for that part's external ID. Both writes return the new version for subsequent updates. A stale version surfaces as `PlasmaApiException` with status 412.

For v1 API responses, `PlasmaApiException.Code` is `null` when the Plasma error code is missing or empty, matching Python's `None` and TypeScript's `undefined`. A missing or empty `request_id` falls back to the `X-Request-Id` header. For OAuth issuer responses, `Code` comes from the non-empty OAuth `error` field.

For interactive authorization, use `TokenProvider.DeviceGrant` and provide a callback that displays the verification URI and user code. For other generated operations use `client.Api.V1`. Use `PlasmaClient.IterateAsync` with an operation returning a `CursorPage<T>` for other cursor-based endpoints.
