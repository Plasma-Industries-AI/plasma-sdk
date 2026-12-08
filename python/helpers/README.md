# Python SDK helpers

Follow the [sandbox quickstart](../../docs/quickstart.md) to run the sample.

For an update, obtain the current version with
`await client.with_etag(client.v1.parts.by_id(part_id).get)` and pass it as
`if_match` to `upsert_part`. A stale version raises `PlasmaApiError` with
status 412. The same client can call the rest of the Kiota API through
`client.v1`. Use `paginate` with a generated list operation that accepts a cursor.

For a public OAuth client, pass `DeviceGrant(client_id, on_prompt)` in place of
`ClientCredentials`. The callback receives the verification URI and user code.
