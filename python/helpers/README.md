# Python SDK helpers

From the SDK checkout root, install the runtime dependencies with
`python -m pip install -r python/helpers/requirements.txt`.

Set `PLASMA_API_URL`, `PLASMA_TOKEN_ISSUER`, `PLASMA_CLIENT_ID`, and
`PLASMA_CLIENT_SECRET` for a service principal with parts read and write
access and an active source system. Use HTTPS except for loopback testing. Choose an unused external ID for the first upsert.

```python
import asyncio
import os

from python.generated.v1.parts.by_external_id.by_external_id_put_request_body import (
    ByExternalIdPutRequestBody,
)
from python.helpers import ClientCredentials, PlasmaClient


async def main():
    credentials = ClientCredentials(os.environ["PLASMA_CLIENT_ID"], os.environ["PLASMA_CLIENT_SECRET"])
    async with PlasmaClient(os.environ["PLASMA_API_URL"], os.environ["PLASMA_TOKEN_ISSUER"], credentials) as client:
        async for part in client.iter_parts():
            print(part.part_number)
        created = await client.upsert_part("MES-101", ByExternalIdPutRequestBody(name="Bracket"))
        print(created.value.id)


asyncio.run(main())
```

For an update, obtain the current version with
`await client.with_etag(client.v1.parts.by_id(part_id).get)` and pass it as
`if_match` to `upsert_part`. A stale version raises `PlasmaApiError` with
status 412. The same client can call the rest of the Kiota API through
`client.v1`. Use `paginate` with a generated list operation that accepts a cursor.

For a public OAuth client, pass `DeviceGrant(client_id, on_prompt)` in place of
`ClientCredentials`. The callback receives the verification URI and user code.
