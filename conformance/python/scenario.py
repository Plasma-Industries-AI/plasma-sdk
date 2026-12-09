import asyncio
import logging
import os
import sys
from dataclasses import replace
from datetime import timedelta
from urllib.parse import urlsplit
from uuid import UUID, uuid4

from kiota_abstractions.base_request_configuration import RequestConfiguration

from python.generated.v1.changes.changes_get_response_data import ChangesGetResponse_data as ChangeEvent
from python.generated.v1.changes.changes_request_builder import ChangesRequestBuilder
from python.generated.v1.import_jobs.import_jobs_post_request_body import ImportJobsPostRequestBody
from python.generated.v1.import_jobs.import_jobs_post_request_body_kind import (
    ImportJobsPostRequestBody_kind as ImportKind,
)
from python.generated.v1.import_jobs.import_jobs_post_request_body_rows import (
    ImportJobsPostRequestBody_rows as ImportRow,
)
from python.generated.v1.import_jobs.import_jobs_post_request_body_rows_payload import (
    ImportJobsPostRequestBody_rows_payload as ImportPayload,
)
from python.generated.v1.import_jobs.import_jobs_post_request_body_rows_payload_member1 import (
    ImportJobsPostRequestBody_rows_payloadMember1 as ImportPayloadObject,
)
from python.generated.v1.import_jobs.item.report.report_request_builder import ReportRequestBuilder
from python.generated.v1.parts.by_external_id.by_external_id_put_request_body import ByExternalIdPutRequestBody
from python.generated.v1.parts.parts_get_response import PartsGetResponse
from python.helpers import ClientCredentials, PlasmaApiError, PlasmaClient, paginate
from python.helpers.client import PartsQuery


class ScenarioFailure(Exception):
    pass


def require(condition: object, message: str) -> None:
    if not condition:
        raise ScenarioFailure(message)


def part_body(external_id: str, name: str = "SDK conformance part") -> ByExternalIdPutRequestBody:
    return ByExternalIdPutRequestBody(name=name, part_number=external_id)


async def auth(client: PlasmaClient) -> None:
    page = await client.v1.parts.get(RequestConfiguration(query_parameters=PartsQuery(limit=1)))
    require(page is not None and page.data is not None, "protected parts page did not decode")


async def traverse_parts(client: PlasmaClient, query: PartsQuery) -> tuple[set[UUID], int]:
    seen = set()
    pages = 0

    async def fetch(cursor: str | None) -> PartsGetResponse:
        nonlocal pages
        page = await client.v1.parts.get(RequestConfiguration(query_parameters=replace(query, cursor=cursor)))
        require(page is not None and page.data is not None, "parts page did not decode")
        require(len(page.data) <= 1, "parts page exceeded the requested size")
        pages += 1
        return page

    async for part in paginate(fetch):
        require(part.id and part.id not in seen, "parts traversal returned a missing or repeated ID")
        seen.add(part.id)
    return seen, pages


async def paging(client: PlasmaClient, run_id: str, owned_ids: set[UUID]) -> None:
    fixtures = []
    for number in range(3):
        external_id = f"page-{number}-{run_id}"
        created = await client.upsert_part(external_id, part_body(external_id))
        part = created.value
        require(part and part.id and part.source_system_id and part.updated_at, "incomplete paging fixture")
        fixtures.append(part)
    expected = {part.id for part in fixtures}
    require(len(expected) == 3, "fixture upserts did not return three distinct IDs")
    owned_ids.update(expected)

    query = PartsQuery(
        limit=1,
        source_system=fixtures[0].source_system_id,
        updated_since=min(part.updated_at for part in fixtures) - timedelta(seconds=1),
    )
    while True:
        seen, pages = await traverse_parts(client, query)
        if expected <= seen:
            require(pages >= 2, "parts traversal did not cross a page boundary")
            return
        await asyncio.sleep(5)


async def idempotent_upsert(client: PlasmaClient, external_id: str, owned_ids: set[UUID]) -> None:
    body = part_body(external_id)
    key = str(uuid4())
    created = await client.upsert_part(external_id, body, idempotency_key=key)
    replay = await client.upsert_part(external_id, body, idempotency_key=key)
    require(created.value and created.value.id and replay.value, "upsert returned no record")
    require(replay.value.id == created.value.id, "replay returned a different record")
    listed = [part.id async for part in client.iter_parts(PartsQuery(part_number=external_id, limit=1))]
    require(listed == [created.value.id], "expected exactly one listed fixture")
    owned_ids.add(created.value.id)


async def if_match(client: PlasmaClient, external_id: str, owned_ids: set[UUID]) -> None:
    created = await client.upsert_part(external_id, part_body(external_id))
    require(created.value and created.value.id and created.etag, "fixture upsert returned no ID or ETag")
    owned_ids.add(created.value.id)
    updated = await client.upsert_part(external_id, part_body(external_id, "Updated"), if_match=created)
    require(updated.value and updated.value.name == "Updated", "conditional update did not apply")
    require(updated.etag and updated.etag != created.etag, "conditional update did not advance the ETag")
    try:
        await client.upsert_part(external_id, part_body(external_id, "Stale"), if_match=created)
    except PlasmaApiError as error:
        require(
            error.status == 412 and error.code == "precondition_failed",
            "stale update returned the wrong status or error code",
        )
    else:
        raise ScenarioFailure("stale update succeeded")


async def change_page(client: PlasmaClient, cursor: str | None):
    query = ChangesRequestBuilder.ChangesRequestBuilderGetQueryParameters(cursor=cursor, limit=1000)
    page = await client.v1.changes.get(RequestConfiguration(query_parameters=query))
    require(page is not None and page.data is not None, "change feed page did not decode")
    return page


def change_event_ids(events: list[ChangeEvent]) -> set[str]:
    event_ids = set()
    for event in events:
        require(
            event.id and event.record_type and event.record_id and event.op and event.changed_at,
            "change feed returned an incomplete event",
        )
        require(event.id not in event_ids, "change feed repeated an event")
        event_ids.add(event.id)
    return event_ids


async def drain_feed(
    client: PlasmaClient, cursor: str | None, owned_ids: set[UUID], prior_ids: set[str],
) -> tuple[str | None, set[str]]:
    seen = prior_ids.copy()
    while True:
        page = await change_page(client, cursor)
        event_ids = change_event_ids(page.data)
        require(seen.isdisjoint(event_ids), "feed replayed an event")
        require(
            all(event.record_id not in owned_ids for event in page.data),
            "feed included a part written by its own source",
        )
        seen.update(event_ids)
        if not page.has_more:
            return page.next_cursor, seen
        require(page.next_cursor and page.next_cursor != cursor, "change feed cursor did not advance")
        cursor = page.next_cursor


async def change_feed(client: PlasmaClient, external_id: str, owned_ids: set[UUID]) -> None:
    checkpoint, prior_ids = await drain_feed(client, None, owned_ids, set())
    created = await client.upsert_part(external_id, part_body(external_id))
    require(created.value and created.value.id, "feed fixture upsert returned no part ID")
    owned_ids.add(created.value.id)
    try:
        async with asyncio.timeout(15):
            while True:
                cursor, _ = await drain_feed(client, checkpoint, owned_ids, prior_ids)
                if cursor and cursor != checkpoint:
                    return
                await asyncio.sleep(1)
    except TimeoutError:
        raise ScenarioFailure("timed out waiting for the change-feed cursor to advance") from None


async def import_report(client: PlasmaClient, external_id: str) -> None:
    payload = ImportPayloadObject(additional_data={
        "external_id": external_id,
        "fields": {"name": "Proposed name", "part_number": external_id},
    })
    row = ImportRow(
        record_type="part",
        payload=ImportPayload(import_jobs_post_request_body_rows_payload_member1=payload),
    )
    job = await client.v1.import_jobs.post(
        ImportJobsPostRequestBody(kind=ImportKind.Reconcile, rows=[row], dry_run=True),
    )
    require(job and job.id, "import job returned no ID")
    job_route = client.v1.import_jobs.by_id(job.id)
    while True:
        status = await job_route.get()
        require(status and status.status, "import job status did not decode")
        if status.status in {"succeeded", "failed", "cancelled"}:
            break
        await asyncio.sleep(1)
    require(status.status == "succeeded" and status.failed_count == 0, "import job did not succeed")

    async def report_page(cursor: str | None):
        query = ReportRequestBuilder.ReportRequestBuilderGetQueryParameters(cursor=cursor)
        return await job_route.report.get(RequestConfiguration(query_parameters=query))

    async for entry in paginate(report_page):
        difference = entry.reconciliation_difference_different
        if difference and difference.external_id == external_id:
            require("name" in (difference.changed_fields or []), "report omitted the changed name")
            return
    raise ScenarioFailure("report omitted the typed difference for the fixture")


async def run() -> int:
    step = "auth"
    try:
        origin = os.environ["PLASMA_BASE_URL"]
        parsed = urlsplit(origin)
        require(not parsed.path and not parsed.query and not parsed.fragment, "expected an API origin")
        credentials = ClientCredentials(os.environ["PLASMA_CLIENT_ID"], os.environ["PLASMA_CLIENT_SECRET"])
        run_id = uuid4().hex
        owned_ids: set[UUID] = set()
        async with PlasmaClient(origin, origin, credentials) as client:
            for step, check, args, timeout in (
                ("auth", auth, (), 120),
                ("paging", paging, (run_id, owned_ids), 180),
                ("idempotent-upsert", idempotent_upsert, (f"replay-{run_id}", owned_ids), 120),
                ("if-match", if_match, (f"version-{run_id}", owned_ids), 120),
                ("change-feed", change_feed, (f"feed-{run_id}", owned_ids), 120),
                ("import-report", import_report, (f"replay-{run_id}",), 120),
            ):
                async with asyncio.timeout(timeout):
                    await check(client, *args)
                print(f"PASS {step}", flush=True)
    except ScenarioFailure as error:
        print(f"{step}: {error}", file=sys.stderr)
        return 1
    except PlasmaApiError as error:
        print(f"{step}: SDK request failed (HTTP {error.status})", file=sys.stderr)
        return 1
    except TimeoutError:
        print(f"{step}: timed out", file=sys.stderr)
        return 1
    except Exception as error:
        print(f"{step}: {type(error).__name__}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    raise SystemExit(asyncio.run(run()))
