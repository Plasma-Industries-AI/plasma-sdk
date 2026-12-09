import asyncio
import logging
import os
import sys
from urllib.parse import urlsplit
from uuid import uuid4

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


async def paging(client: PlasmaClient, run_id: str) -> None:
    expected = set()
    for number in range(3):
        external_id = f"page-{number}-{run_id}"
        created = await client.upsert_part(external_id, part_body(external_id))
        require(created.value and created.value.id, "fixture upsert returned no part ID")
        expected.add(created.value.id)
    require(len(expected) == 3, "fixture upserts did not return three distinct IDs")

    seen = set()
    async for part in client.iter_parts(PartsQuery(limit=1)):
        require(part.id and part.id not in seen, "parts traversal returned a missing or repeated ID")
        seen.add(part.id)
    require(expected <= seen, "parts traversal missed a fixture")


async def idempotent_upsert(client: PlasmaClient, external_id: str) -> None:
    body = part_body(external_id)
    key = str(uuid4())
    created = await client.upsert_part(external_id, body, idempotency_key=key)
    replay = await client.upsert_part(external_id, body, idempotency_key=key)
    require(created.value and created.value.id and replay.value, "upsert returned no record")
    require(replay.value.id == created.value.id, "replay returned a different record")
    listed = [part.id async for part in client.iter_parts(PartsQuery(part_number=external_id, limit=1))]
    require(listed == [created.value.id], "expected exactly one listed fixture")


async def if_match(client: PlasmaClient, external_id: str) -> None:
    created = await client.upsert_part(external_id, part_body(external_id))
    require(created.value and created.value.id and created.etag, "fixture upsert returned no ID or ETag")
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


async def change_feed(client: PlasmaClient, external_id: str) -> None:
    checkpoint = None
    prior_ids = set()
    while True:
        page = await change_page(client, checkpoint)
        event_ids = change_event_ids(page.data)
        require(prior_ids.isdisjoint(event_ids), "initial feed repeated an event")
        prior_ids.update(event_ids)
        if not page.has_more:
            checkpoint = page.next_cursor
            break
        require(page.next_cursor and page.next_cursor != checkpoint, "change feed cursor did not advance")
        checkpoint = page.next_cursor

    created = await client.upsert_part(external_id, part_body(external_id))
    require(created.value and created.value.id, "feed fixture upsert returned no part ID")
    try:
        async with asyncio.timeout(15):
            while True:
                page = await change_page(client, checkpoint)
                require(prior_ids.isdisjoint(change_event_ids(page.data)), "resumed feed replayed an event")
                require(
                    all(event.record_id != created.value.id for event in page.data),
                    "resumed feed included the source's own part",
                )
                if page.next_cursor and page.next_cursor != checkpoint:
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
        async with PlasmaClient(origin, origin, credentials) as client:
            for step, check, args in (
                ("auth", auth, ()),
                ("paging", paging, (run_id,)),
                ("idempotent-upsert", idempotent_upsert, (f"replay-{run_id}",)),
                ("if-match", if_match, (f"version-{run_id}",)),
                ("change-feed", change_feed, (f"feed-{run_id}",)),
                ("import-report", import_report, (f"replay-{run_id}",)),
            ):
                async with asyncio.timeout(120):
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
