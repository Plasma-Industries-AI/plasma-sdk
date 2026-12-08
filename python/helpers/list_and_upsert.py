import argparse
import asyncio
import os

from kiota_abstractions.base_request_configuration import RequestConfiguration

from ..generated.v1.changes.changes_request_builder import ChangesRequestBuilder
from ..generated.v1.parts.by_external_id.by_external_id_put_request_body import (
    ByExternalIdPutRequestBody,
)
from . import ClientCredentials, PlasmaClient


async def main(external_id: str) -> None:
    credentials = ClientCredentials(
        os.environ["PLASMA_CLIENT_ID"],
        os.environ["PLASMA_CLIENT_SECRET"],
        scope="parts:read parts:write sync:read",
    )
    async with PlasmaClient(
        os.environ["PLASMA_API_URL"], os.environ["PLASMA_TOKEN_ISSUER"], credentials
    ) as client:
        async for part in client.iter_parts():
            print(part.part_number)
        created = await client.upsert_part(external_id, ByExternalIdPutRequestBody(name="Bracket"))
        print("Upserted", created.value.id)

        query = ChangesRequestBuilder.ChangesRequestBuilderGetQueryParameters(
            cursor=os.environ.get("PLASMA_CHANGE_CURSOR") or None
        )
        changes = await client.v1.changes.get(RequestConfiguration(query_parameters=query))
        if changes is None:
            raise RuntimeError("The change feed response was empty.")
        next_cursor = changes.next_cursor or "(none)"
        print(f"Changes: {len(changes.data or [])}. More: {changes.has_more}. Next cursor: {next_cursor}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("external_id", help="A new external part ID")
    asyncio.run(main(parser.parse_args().external_id))
