# SDK conformance

Each language provides an executable `conformance/<language>/run.sh` that tests the SDK from
the current checkout. The harness discovers `conformance/*/run.sh` automatically.

The runner takes these three inputs.

| Variable | Value |
|---|---|
| `PLASMA_BASE_URL` | The API origin with no trailing slash |
| `PLASMA_CLIENT_ID` | The confidential client ID of a service principal linked to an active source system |
| `PLASMA_CLIENT_SECRET` | That client's secret |

Grant the principal `parts:read`, `parts:write`, `sync:read`, and `sync:write`. Use a test org.
The runner creates parts and an import job. Each fixture external ID includes a per-run random
suffix so the same org can be reused. Create every part fixture through
`PUT /v1/parts/by-external-id` with the run's principal, so the source owns the part. The same
entry point works against a local stack or DEV.

Validate all three inputs before making any HTTP call. A missing or empty input must name the
variable on stderr and exit nonzero. Scenario requests use only public `/v1` and `/oauth` routes
through the SDK. Keep HTTP debug logging off and never print the client secret or access token.

Run the steps in order. Exit zero only after all six pass. On failure, exit nonzero and name the
failing step on stderr.

| Step | Required assertions |
|---|---|
| `auth` | Use SDK client credentials to obtain a token from `/oauth/token` and successfully read a protected collection. |
| `paging` | Create at least three parts through `PUT /v1/parts/by-external-id`. Traverse parts through the SDK at a page size of one and verify every fixture ID appears with no duplicate IDs in the traversal. |
| `idempotent-upsert` | Repeat the same upsert with the same external ID, payload, and `Idempotency-Key`. Verify both responses identify the same record and a list returns exactly one record for the fixture. |
| `if-match` | Use a part created by the run through `PUT /v1/parts/by-external-id`. Capture its ETag, update it with that ETag, then attempt another update with the stale ETag and a fresh idempotency key. Require the SDK's typed HTTP 412 error with code `precondition_failed`. |
| `change-feed` | Drain the feed to its checkpoint and save the cursor and prior event IDs. Create a fresh part through `PUT /v1/parts/by-external-id`, resume from the checkpoint, and verify its upsert event appears without replaying any prior event. |
| `import-report` | Submit a one-row dry-run reconciliation that changes the name of a part owned by the run's source. Poll to a terminal state and require success. Verify the SDK decodes a typed `different` report row for that external ID with `name` among the changed fields. |
