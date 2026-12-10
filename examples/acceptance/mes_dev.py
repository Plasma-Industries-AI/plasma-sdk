"""Run the DEV MES acceptance checks against the checkout Python SDK."""

import argparse
import asyncio
import json
import os
import re
import sys
from collections.abc import Awaitable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from time import monotonic
from uuid import UUID, uuid4

import httpx
from kiota_abstractions.base_request_configuration import RequestConfiguration
from plasma_sdk.generated.v1.changes.changes_request_builder import ChangesRequestBuilder
from plasma_sdk.generated.v1.import_jobs.import_jobs_post_request_body import ImportJobsPostRequestBody
from plasma_sdk.generated.v1.import_jobs.import_jobs_post_request_body_kind import (
    ImportJobsPostRequestBody_kind as ImportKind,
)
from plasma_sdk.generated.v1.import_jobs.import_jobs_post_request_body_rows import (
    ImportJobsPostRequestBody_rows as ImportRow,
)
from plasma_sdk.generated.v1.import_jobs.import_jobs_post_request_body_rows_payload import (
    ImportJobsPostRequestBody_rows_payload as ImportPayload,
)
from plasma_sdk.generated.v1.import_jobs.import_jobs_post_request_body_rows_payload_member1 import (
    ImportJobsPostRequestBody_rows_payloadMember1 as ImportPayloadObject,
)
from plasma_sdk.generated.v1.import_jobs.item.import_jobs_item_request_builder import ImportJobsItemRequestBuilder
from plasma_sdk.generated.v1.operations.item.work_instruction.work_instruction_put_request_body import (
    WorkInstructionPutRequestBody,
)
from plasma_sdk.generated.v1.operations.item.work_instruction.work_instruction_put_request_body_member1 import (
    WorkInstructionPutRequestBodyMember1,
)
from plasma_sdk.generated.v1.operation_starts.operation_starts_post_request_body import OperationStartsPostRequestBody
from plasma_sdk.generated.v1.operation_starts.operation_starts_post_request_body_operation import (
    OperationStartsPostRequestBody_operation as DispatchOperation,
)
from plasma_sdk.generated.v1.operation_starts.operation_starts_post_request_body_operation_member1 import (
    OperationStartsPostRequestBody_operationMember1 as OperationId,
)
from plasma_sdk.generated.v1.operation_starts.operation_starts_post_request_body_work_order import (
    OperationStartsPostRequestBody_work_order as DispatchOrder,
)
from plasma_sdk.generated.v1.operation_starts.operation_starts_post_request_body_work_order_member1 import (
    OperationStartsPostRequestBody_work_orderMember1 as OrderId,
)
from plasma_sdk.generated.v1.revisions.item.release_requests.release_requests_post_request_body import (
    ReleaseRequestsPostRequestBody,
)
from plasma_sdk.generated.v1.revisions.item.release_requests.release_requests_post_request_body_meaning import (
    ReleaseRequestsPostRequestBody_meaning as SignatureMeaning,
)
from plasma_sdk.generated.v1.parts.by_external_id.by_external_id_put_request_body import (
    ByExternalIdPutRequestBody,
)
from plasma_sdk.generated.v1.parts.item.revisions.revisions_post_request_body import (
    RevisionsPostRequestBody,
)
from plasma_sdk.generated.v1.revisions.item.external_release.external_release_post_request_body import (
    ExternalReleasePostRequestBody,
)
from plasma_sdk.generated.v1.revisions.item.bom.bom_put_request_body import BomPutRequestBody
from plasma_sdk.generated.v1.revisions.item.bom.bom_put_request_body_lines import (
    BomPutRequestBody_lines,
)
from plasma_sdk.generated.v1.revisions.item.operations.operations_post_request_body import (
    OperationsPostRequestBody,
)
from plasma_sdk.generated.v1.revisions.item.patch_request_body import PatchRequestBody
from plasma_sdk.generated.v1.revisions.item.patch_request_body_member1 import PatchRequestBodyMember1
from plasma_sdk.generated.v1.work_instructions.by_external_id.by_external_id_put_request_body import (
    ByExternalIdPutRequestBody as InstructionBody,
)
from plasma_sdk.generated.v1.work_instructions.by_external_id.by_external_id_put_request_body_items import (
    ByExternalIdPutRequestBody_items as InstructionItem,
)
from plasma_sdk.generated.v1.work_instructions.by_external_id.by_external_id_put_request_body_items_fields import (
    ByExternalIdPutRequestBody_items_fields as InstructionField,
)
from plasma_sdk.generated.v1.work_instructions.by_external_id.by_external_id_put_request_body_items_fields_type import (
    ByExternalIdPutRequestBody_items_fields_type as InstructionFieldType,
)
from plasma_sdk.generated.v1.work_instructions.by_external_id.by_external_id_request_builder import (
    ByExternalIdRequestBuilder as InstructionBuilder,
)
from plasma_sdk.generated.v1.work_orders.by_external_id.by_external_id_put_request_body import (
    ByExternalIdPutRequestBody as OrderBody,
)
from plasma_sdk.generated.v1.work_orders.by_external_id.by_external_id_request_builder import (
    ByExternalIdRequestBuilder as OrderBuilder,
)
from plasma_sdk.generated.v1.work_orders.work_orders_post_request_body import WorkOrdersPostRequestBody
from plasma_sdk.generated.v1.work_orders.work_orders_request_builder import WorkOrdersRequestBuilder
from plasma_sdk.generated.v1.import_jobs.item.report.report_request_builder import ReportRequestBuilder
from plasma_sdk.generated.v1.parts.get_sort_query_parameter_type import GetSortQueryParameterType
from plasma_sdk.helpers import ClientCredentials, DeviceGrant, DevicePrompt, PlasmaApiError, PlasmaClient, paginate
from plasma_sdk.helpers.client import PartsQuery


ROOT = Path(__file__).resolve().parents[2]
DEVICE_GRANT = "urn:ietf:params:oauth:grant-type:device_code"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def literal(text: str, name: str) -> str:
    match = re.search(rf'^\s*{name}\s*=\s*"([^"]+)"\s*$', text, re.MULTILINE)
    if match is None:
        raise ValueError(f"Missing Terraform literal {name}")
    return match.group(1)


def dev_origins(infra: Path) -> tuple[str, str, str]:
    tfvars = (infra / "envs/dev/terraform.tfvars").read_text()
    product = (infra / "modules/product-root/main.tf").read_text()
    domains = (infra / "modules/product-domains/main.tf").read_text()
    env = literal(tfvars, "env")
    require(env == "dev", "Acceptance requires DEV Terraform variables")
    canonical = (infra / "modules/canonical-domain/main.tf").read_text()
    domain = f"{env}.{literal(canonical, 'value')}"
    api = f"https://{literal(domains, 'api')}.{domain}"
    web = f"https://{literal(domains, 'app')}.{domain}"
    require(
        re.search(r'name\s*=\s*"PUBLIC_API_ISSUER",\s*value\s*=\s*local\.api_origin\b', product)
        is not None,
        "The DEV issuer is no longer configured from the product API origin",
    )
    return api, web, api


async def preflight(api: str, web: str, issuer: str) -> None:
    sdk_source = Path(sys.modules[PlasmaClient.__module__].__file__).resolve()
    require(sdk_source.is_relative_to(ROOT / "python"), "Install the checkout SDK with python -m pip install -e ./python")
    async with httpx.AsyncClient(timeout=15) as http:
        metadata = await http.get(f"{issuer}/.well-known/oauth-authorization-server")
        metadata.raise_for_status()
        body = metadata.json()
        require(body["issuer"] == issuer, "OAuth metadata issuer differs from Terraform")
        require(body["token_endpoint"] == f"{issuer}/oauth/token", "Unexpected token endpoint")
        require(
            {"client_credentials", DEVICE_GRANT} <= set(body["grant_types_supported"]),
            "Required OAuth grants are missing",
        )
        print(f"PASS GET {metadata.url} → {metadata.status_code}, issuer and grants verified")
        spec = await http.get(f"{api}/v1/openapi.json")
        spec.raise_for_status()
        pinned = json.loads((ROOT / "spec/openapi.v1.json").read_text())
        require(spec.json() == pinned, "DEV OpenAPI differs from the SDK's pinned contract")
        print(f"PASS GET {spec.url} → {spec.status_code}, matches SDK OpenAPI")
        anonymous = await http.get(f"{api}/v1/parts")
        error = anonymous.json()
        require(
            anonymous.status_code == 401 and error["code"] == "invalid_token"
            and bool(error["request_id"]),
            "Anonymous public API read did not return the documented ErrorResponse",
        )
        print(f"PASS GET {anonymous.url} → 401 invalid_token, request_id={error['request_id']}")
        app = await http.get(web)
        app.raise_for_status()
        print(f"PASS GET {app.url} → {app.status_code}, web host reachable")


async def scoped_read(api: str, issuer: str, credentials: ClientCredentials | DeviceGrant) -> None:
    async with PlasmaClient(api, issuer, credentials, max_attempts=1) as client:
        response = await client.v1.parts.get(
            RequestConfiguration(query_parameters=PartsQuery(limit=1)),
        )
        require(response is not None and response.data is not None, "Parts page did not decode")
        print(f"PASS GET /v1/parts?limit=1 → 200, decoded {len(response.data)} parts")


def if_match(etag: str | None) -> RequestConfiguration:
    require(etag is not None, "SDK did not receive an ETag")
    configuration = RequestConfiguration()
    configuration.headers.add("If-Match", etag)
    return configuration


async def expect_error(action: Awaitable[object], status: int, code: str) -> None:
    try:
        await action
    except PlasmaApiError as error:
        require((error.status, error.code) == (status, code), f"Unexpected API error {error.status} {error.code}")
        require(bool(error.request_id), "ErrorResponse did not include a request ID")
        print(f"PASS HTTP {status} {code}, request_id={error.request_id}")
    else:
        raise RuntimeError(f"Expected HTTP {status} {code}")


async def exercise_resources(client: PlasmaClient) -> None:
    run_id = f"mes-acceptance-{uuid4().hex[:12]}"
    print(f"Resource fixture prefix {run_id}", flush=True)
    part_body = ByExternalIdPutRequestBody(name="MES acceptance assembly", part_number=run_id)
    part = await client.upsert_part(run_id, part_body)
    require(part.value is not None and part.value.id is not None, "Part fixture upsert returned no ID")
    print(f"PASS PUT /v1/parts/by-external-id, fixture {part.value.id}")

    revisions = client.v1.parts.by_id(part.value.id).revisions
    listed = await revisions.get()
    drafts = [item for item in (listed.data or []) if item.state == "draft"] if listed else []
    require(len(drafts) == 1 and drafts[0].id is not None, "New part did not have one initial draft")
    revision = client.v1.revisions.by_id(drafts[0].id)
    draft = await client.with_etag(revision.get)
    update = PatchRequestBody(patch_request_body_member1=PatchRequestBodyMember1(label="B"))
    updated = await client.with_etag(lambda: revision.patch(update, if_match(draft.etag)))
    require(updated.value is not None and updated.value.label == "B", "Draft label did not update")
    await expect_error(revision.patch(update, if_match(draft.etag)), 412, "precondition_failed")
    print(f"PASS PATCH /v1/revisions/{drafts[0].id}, label changed to B")

    operation = await client.with_etag(lambda: revision.operations.post(
        OperationsPostRequestBody(name="Inspect assembly"), if_match(updated.etag),
    ))
    require(operation.value is not None and operation.value.id is not None, "Operation create returned no ID")
    plan = await revision.plan.get()
    require(
        plan is not None and any(item.id == operation.value.id for item in plan.operations or []),
        "Created operation is missing from the revision plan",
    )
    print(f"PASS GET revision plan, operation {operation.value.id} is present")

    component = await client.upsert_part(
        f"{run_id}-component", ByExternalIdPutRequestBody(name="MES acceptance component", part_number=f"{run_id}-component"),
    )
    require(component.value is not None and component.value.id is not None, "Component upsert returned no ID")
    current = await client.with_etag(revision.get)
    line = BomPutRequestBody_lines(component_part_id=component.value.id, quantity="1")
    bom = await client.with_etag(lambda: revision.bom.put(BomPutRequestBody(lines=[line]), if_match(current.etag)))
    require(bom.value is not None, "BOM replacement did not decode")
    print("PASS PUT revision BOM, replacement decoded")
    cycle = BomPutRequestBody_lines(component_part_id=part.value.id, quantity="1")
    require(part.value.source_system_id is not None, "Part fixture has no source")
    require(part.value.updated_at is not None and component.value.updated_at is not None,
            "Part fixture has no update timestamp")
    updated_since = min(part.value.updated_at, component.value.updated_at) - timedelta(seconds=1)
    expected = [part.value.id, component.value.id]
    for sort, order in ((GetSortQueryParameterType.Part_number, expected),
                        (GetSortQueryParameterType.Minus_part_number, expected[::-1])):
        query = PartsQuery(
            limit=200, source_system=part.value.source_system_id, sort=sort, updated_since=updated_since,
        )
        deadline = monotonic() + 180
        while True:
            found = []
            async for row in client.iter_parts(query):
                if row.id in expected:
                    found.append(row.id)
                    if len(found) == len(expected):
                        break
            if len(found) == len(expected) or monotonic() >= deadline:
                break
            await asyncio.sleep(5)
        require(found == order, f"Unexpected fixture part order for {sort.value}")
    print("PASS parts sort ascending and descending")
    component_revisions = await client.v1.parts.by_id(component.value.id).revisions.get()
    component_drafts = [item for item in (component_revisions.data or []) if item.state == "draft"] if component_revisions else []
    require(len(component_drafts) == 1 and component_drafts[0].id is not None, "Component did not have one initial draft")
    child_revision = client.v1.revisions.by_id(component_drafts[0].id)
    fresh = await client.with_etag(child_revision.get)
    await expect_error(child_revision.bom.put(BomPutRequestBody(lines=[cycle]), if_match(fresh.etag)), 422, "bom_cycle")

    instruction = await client.v1.work_instructions.by_external_id.put(
        InstructionBody(name=f"{run_id} inspection", items=[InstructionItem(
            item_key="inspect", name="Inspect the assembly",
            fields=[InstructionField(field_key="ok", name="OK", type=InstructionFieldType.Toggle, required=True)],
        )]),
        RequestConfiguration(query_parameters=InstructionBuilder.ByExternalIdRequestBuilderPutQueryParameters(
            external_id=f"{run_id}-instruction",
        )),
    )
    require(instruction is not None and instruction.id is not None, "Instruction upsert returned no ID")
    current = await client.with_etag(revision.get)
    link = WorkInstructionPutRequestBody(
        work_instruction_put_request_body_member1=WorkInstructionPutRequestBodyMember1(
            work_instruction_id=instruction.id,
        ),
    )
    linked = await client.v1.operations.by_id(operation.value.id).work_instruction.put(link, if_match(current.etag))
    require(linked is not None, "Operation instruction link did not decode")
    print(f"PASS work instruction {instruction.id} upsert and link")

    current = await client.with_etag(revision.get)
    release = await revision.external_release.post(ExternalReleasePostRequestBody(
        approved_by="MES acceptance", released_at=datetime.now(UTC).isoformat().replace("+00:00", "Z"),
    ), if_match(current.etag))
    require(release is not None and release.state == "released", "Revision did not reach released state")
    print(f"PASS revision {drafts[0].id} external release")

    orders = client.v1.work_orders
    plasma_order = await client.with_etag(lambda: orders.post(WorkOrdersPostRequestBody(
        part_id=part.value.id, serial_number=f"{run_id}-plasma",
    )))
    require(plasma_order.value is not None and plasma_order.value.id is not None, "Plain work-order create returned no ID")
    require(plasma_order.value.source_system_id is None, "Plain POST should create a Plasma-owned work order")
    await expect_error(
        orders.by_id(plasma_order.value.id).cancel.post(if_match(plasma_order.etag)),
        409, "record_externally_owned",
    )
    order = await orders.by_external_id.put(
        OrderBody(part_id=part.value.id, serial_number=run_id),
        RequestConfiguration(query_parameters=OrderBuilder.ByExternalIdRequestBuilderPutQueryParameters(
            external_id=f"{run_id}-order",
        )),
    )
    require(order is not None and order.id is not None, "Work order create returned no ID")
    print(f"PASS PUT /v1/work-orders/by-external-id → {order.id}, owner={order.source_system_id}")
    listing = await orders.get(RequestConfiguration(
        query_parameters=WorkOrdersRequestBuilder.WorkOrdersRequestBuilderGetQueryParameters(part=part.value.id),
    ))
    require(listing is not None and any(item.id == order.id for item in listing.data or []), "Work order missing from list")
    print(f"PASS GET /v1/work-orders contains {order.id}")
    order_route = orders.by_id(order.id)
    found = await client.with_etag(order_route.get)
    require(found.value is not None and found.value.id == order.id, "Work order read returned a different ID")
    print(f"PASS GET /v1/work-orders/{order.id}")
    cancelled = await order_route.cancel.post(if_match(found.etag))
    require(cancelled is not None and cancelled.status == "cancelled", "Work order did not reach cancelled status")
    print(f"PASS work order {order.id} create, list, get and cancel")

    new_draft = await revisions.post(RevisionsPostRequestBody(label="C"))
    require(new_draft is not None and new_draft.state == "draft", "Draft creation after release failed")
    print(f"PASS POST draft revision, created {new_draft.id}")


def import_row(record_type: str, external_id: str, **fields: object) -> ImportRow:
    payload = ImportPayloadObject(additional_data={"external_id": external_id, "fields": fields})
    return ImportRow(
        record_type=record_type,
        payload=ImportPayload(import_jobs_post_request_body_rows_payload_member1=payload),
    )


async def wait_for_job(job: ImportJobsItemRequestBuilder):
    deadline = monotonic() + 120
    last_progress = None
    while monotonic() < deadline:
        status = await job.get()
        require(status is not None, "Import job status did not decode")
        progress = (status.status, status.pending_count, status.succeeded_count, status.failed_count)
        if progress != last_progress:
            print(f"GET import job {status.id} → {progress}")
            last_progress = progress
        if status.status in {"succeeded", "failed", "cancelled"}:
            return status
        await asyncio.sleep(2)
    raise TimeoutError("Import job didn't reach a terminal state in two minutes")


async def exercise_import(client: PlasmaClient, released_revision: UUID) -> None:
    prefix = f"mes-import-{uuid4().hex[:12]}"
    parent, child, revision, order = (f"{prefix}-{suffix}" for suffix in ("parent", "child", "rev", "order"))
    rows = [
        import_row("bom", f"{prefix}-bom", revision_external_id=revision,
                   lines=[{"component_part_external_id": child, "quantity": "1"}]),
        import_row("revision", revision, part_external_id=parent, label="A"),
        import_row("part", child, name="MES imported component", part_number=child),
        import_row("work_order", order, revision_id=str(released_revision), serial_number=order),
        import_row("work_order", f"{order}-draft", part_external_id=parent, serial_number=f"{order}-draft"),
        import_row("part", parent, name="MES imported assembly", part_number=parent),
        import_row("part", f"{prefix}-invalid"),
    ]
    unsuccessful = []
    for dry_run in (True, False):
        created = await client.v1.import_jobs.post(
            ImportJobsPostRequestBody(kind=ImportKind.Load, rows=rows, dry_run=dry_run),
        )
        require(created is not None and created.id is not None, "Import job creation returned no ID")
        print(f"POST /v1/import-jobs → {created.id}, dry_run={dry_run}")
        job = client.v1.import_jobs.by_id(created.id)
        status = await wait_for_job(job)
        failed = await job.failed_rows.get()
        failures = [(row.record_type, row.error_code) for row in (failed.data or [])] if failed else []
        print(f"GET import job {created.id} failed rows → {failures}")
        expected_failures = {("part", "invalid_row"), ("work_order", "no_released_revision")}
        if (status.status != "failed" or status.failed_count != len(expected_failures)
                or len(failures) != len(expected_failures) or set(failures) != expected_failures
                or status.succeeded_count != len(rows) - len(expected_failures)):
            unsuccessful.append(created.id)

        query = PartsQuery(part_number=parent)
        visible = [part async for part in client.iter_parts(query)]
        require(bool(visible) != dry_run, "Bulk-load fixture visibility disagrees with dry_run")

    require(not unsuccessful, f"Unexpected row outcomes in import jobs {unsuccessful}")
    for _ in range(5):
        pending = await client.v1.import_jobs.post(
            ImportJobsPostRequestBody(kind=ImportKind.Load, rows=rows, dry_run=True),
        )
        require(pending is not None and pending.id is not None, "Cancellation job returned no ID")
        job = client.v1.import_jobs.by_id(pending.id)
        outcome = await job.cancel.post()
        require(outcome is not None, "Import cancel response did not decode")
        if outcome.status == "cancelled":
            result = await wait_for_job(job)
            require(result.status == "cancelled", "Import job did not stay cancelled")
            print(f"PASS import job {pending.id} cancelled")
            return
        require(outcome.status in {"failed", "succeeded"}, f"Unexpected cancel response {outcome.status}")
    raise RuntimeError("Five import jobs reached terminal state before cancel")


async def next_change_page(client: PlasmaClient, cursor: str | None, limit: int):
    query = ChangesRequestBuilder.ChangesRequestBuilderGetQueryParameters(cursor=cursor, limit=limit)
    return await client.v1.changes.get(RequestConfiguration(query_parameters=query))


async def exercise_reconciliation(writer: PlasmaClient, observer: PlasmaClient) -> None:
    cursor = None
    for _ in range(30):
        history = await next_change_page(observer, cursor, 1000)
        require(history is not None, "Change feed page did not decode")
        cursor = history.next_cursor or cursor
        if not history.has_more:
            break
    else:
        raise RuntimeError("Change feed history exceeded the acceptance budget")

    external_id = f"mes-reconcile-{uuid4().hex[:12]}"
    item = await writer.upsert_part(external_id, ByExternalIdPutRequestBody(name="Before", part_number=external_id))
    require(item.value is not None and item.value.id is not None, "Reconciliation fixture returned no part ID")
    part_id = item.value.id
    retiring_id = f"{external_id}-retire"
    retiring = await writer.upsert_part(retiring_id, ByExternalIdPutRequestBody(name="Retire", part_number=retiring_id))
    require(retiring.value is not None and retiring.value.id is not None, "Retirement fixture returned no ID")
    row = import_row("part", external_id, name="After", part_number=external_id)
    for dry_run in (True, False):
        created = await writer.v1.import_jobs.post(
            ImportJobsPostRequestBody(kind=ImportKind.Reconcile, rows=[row], dry_run=dry_run),
        )
        require(created is not None and created.id is not None, "Reconciliation job returned no ID")
        job = writer.v1.import_jobs.by_id(created.id)
        status = await wait_for_job(job)
        require(status.status == "succeeded" and status.failed_count == 0, "Reconciliation failed")
        async def report_page(cursor: str | None):
            query = ReportRequestBuilder.ReportRequestBuilderGetQueryParameters(cursor=cursor)
            page = await job.report.get(RequestConfiguration(query_parameters=query))
            require(page is not None and page.data is not None, "Reconciliation report did not decode")
            return page

        async with asyncio.timeout(60):
            report = [entry async for entry in paginate(report_page)]
        missing = [entry.reconciliation_difference_missing_in_source for entry in report
                   if entry.reconciliation_difference_missing_in_source is not None]
        require(len(missing) == 1 and missing[0].external_id == retiring_id,
                "Reconciliation snapshot includes changes outside the two fixtures")
        if dry_run:
            differences = [entry.reconciliation_difference_different for entry in report
                           if entry.reconciliation_difference_different is not None]
            require(len(report) == 2 and len(differences) == 1 and differences[0].external_id == external_id
                    and "name" in (differences[0].changed_fields or []),
                    "Reconciliation snapshot includes changes outside the two fixtures or omitted the name difference")
        else:
            outcome = missing[0].retirement
            require(len(report) == 1 and outcome is not None and outcome.reconciliation_retirement_retired is not None,
                    "Apply did not decode the fixture retirement")
        retired_part = await writer.v1.parts.by_id(retiring.value.id).get()
        require(retired_part is not None and (retired_part.archived_at is None) == dry_run,
                "Retirement fixture state disagrees with dry_run")
        part = await writer.v1.parts.by_id(part_id).get()
        require(part is not None and part.name == ("Before" if dry_run else "After"), "Reconciled part has the wrong name")
        print(f"PASS reconciliation {created.id}, dry_run={dry_run}, observed name {part.name}")

    ids = set()
    changes = []
    deadline = monotonic() + 45
    while monotonic() < deadline:
        page = await next_change_page(observer, cursor, 100)
        require(page is not None, "Change feed page did not decode")
        for event in page.data or []:
            require(event.id not in ids, f"Change feed repeated {event.id}")
            ids.add(event.id)
            if event.record_id == part_id:
                changes.append(event)
        cursor = page.next_cursor or cursor
        if not page.has_more:
            if len(changes) >= 2:
                break
            await asyncio.sleep(1)
    require(not page.has_more, "Feed did not drain within the acceptance window")
    require(len(changes) == 2 and all(event.op == "upsert" for event in changes), "Feed omitted or repeated fixture writes")
    require(int(changes[0].id) < int(changes[1].id), "Fixture upsert and reconcile feed events were out of order")
    require(cursor is not None, "Change feed did not return a resumable cursor")
    resumed = await next_change_page(observer, cursor, 1)
    require(resumed is not None and all(event.id not in ids for event in resumed.data or []), "Resumed cursor repeated an event")
    print(f"PASS ordered change feed and cursor resume, fixture events {[event.id for event in changes]}")


async def exercise_results(client: PlasmaClient, session_id: UUID, expected_finality: str, evidence: bool) -> None:
    route = client.v1.sessions.by_id(session_id).results
    results = await route.get()
    findings = await route.findings.get()
    require(results is not None and results.session_id == session_id, "Session results did not decode")
    require(findings is not None and findings.session_id == session_id, "Session findings did not decode")
    require(results.finality == expected_finality and findings.finality == expected_finality,
            f"Expected {expected_finality} results and findings")
    require(bool(results.steps), "Fixture did not return checklist steps")
    require(bool(findings.findings), "Fixture did not return findings")
    if evidence:
        require(any(link.url for finding in findings.findings for link in finding.evidence or []),
                "Fixture finding did not have an evidence link")
    print(f"PASS SDK checklist and findings read for {session_id}, finality={expected_finality}")
    cursor = None
    for _ in range(30):
        page = await next_change_page(client, cursor, 1000)
        require(page is not None, "Results change feed did not decode")
        event = next((row for row in page.data or [] if row.record_id == session_id and row.record_type == "session"), None)
        if event is not None:
            print(f"PASS session results feed event {event.id}")
            return
        if not page.has_more:
            break
        cursor = page.next_cursor
    raise RuntimeError("No change-feed entry for the simulated session")


async def run_conformance(api: str) -> None:
    script = ROOT / "conformance/python/run.sh"
    require(script.is_file(), "Python SDK conformance runner is missing from this checkout")
    process = await asyncio.create_subprocess_exec("bash", str(script), cwd=ROOT, env={
        **os.environ,
        "PLASMA_BASE_URL": api,
    })
    require(await process.wait() == 0, "Python SDK conformance failed")


def idempotency() -> RequestConfiguration:
    config = RequestConfiguration()
    config.headers.add("Idempotency-Key", str(uuid4()))
    return config


async def exercise_dispatch(client: PlasmaClient, order: UUID, operation: UUID, badge: str, serial: str) -> None:
    starts = client.v1.operation_starts
    created = await starts.post(OperationStartsPostRequestBody(
        work_order=DispatchOrder(operation_starts_post_request_body_work_order_member1=OrderId(id=order)),
        operation=DispatchOperation(operation_starts_post_request_body_operation_member1=OperationId(id=operation)),
        operator_badge=badge,
        serial=serial,
    ), idempotency())
    require(created is not None and created.dispatch_id is not None, "Dispatch start returned no ID")
    cancelled = await starts.by_id(created.dispatch_id).cancel.post(idempotency())
    require(cancelled is not None and cancelled.dispatch_id == created.dispatch_id, "Dispatch cancel returned a different ID")
    print(f"PASS operation start and cancel, dispatch {created.dispatch_id}")


async def exercise_release_request(client: PlasmaClient, revision_id: UUID, web: str) -> None:
    route = client.v1.revisions.by_id(revision_id).release_requests
    requested = await route.post(ReleaseRequestsPostRequestBody(meaning=SignatureMeaning.Approved), idempotency())
    require(requested is not None and requested.id is not None and requested.status == "pending",
            "Release request did not reach pending")
    require(requested.signing_url == f"{web}/product-process/revisions/{revision_id}", "Unexpected DEV signing URL")
    print(f"PASS pending release request {requested.id}, open {requested.signing_url}")


async def exercise_rate_limit(api: str, issuer: str, credentials: ClientCredentials) -> None:
    async with httpx.AsyncClient(timeout=15) as http:
        token = await http.post(f"{issuer}/oauth/token", data={
            "grant_type": "client_credentials", "client_id": credentials.client_id,
            "client_secret": credentials.client_secret, "scope": "parts:read",
        })
        token.raise_for_status()
        headers = {"Authorization": "Bearer " + token.json()["access_token"]}
        url = f"{api}/v1/parts?limit=1"
        baseline = await http.get(url, headers=headers)
        if baseline.status_code != 429:
            baseline.raise_for_status()
        limit = int(baseline.headers["RateLimit-Limit"])
        require(0 < limit <= 650, "Principal limit exceeds the DEV test budget")
        def verify_throttle(response: httpx.Response) -> None:
            body = response.json()
            require(body["code"] == "rate_limited" and bool(body["request_id"]), "Incomplete rate-limit error")
            require(int(response.headers["Retry-After"]) > 0, "Missing rate-limit retry interval")
            require(int(response.headers["RateLimit-Limit"]) == limit
                    and response.headers["RateLimit-Remaining"] == "0", "Unexpected throttle budget")
            print(f"PASS principal 429 rate_limited with headers, request_id={body['request_id']}")

        if baseline.status_code == 429:
            verify_throttle(baseline)
            return
        await asyncio.sleep(61 - datetime.now(UTC).timestamp() % 60)
        for _ in range((limit + 23) // 8):
            batch = await asyncio.gather(*(http.get(url, headers=headers) for _ in range(8)))
            for response in batch:
                if response.status_code == 429:
                    verify_throttle(response)
                    return
                response.raise_for_status()
        raise RuntimeError("Rate limit was not reached within the DEV test budget")


async def run(args: argparse.Namespace) -> None:
    api, web, issuer = dev_origins(args.infra)
    await preflight(api, web, issuer)
    if args.conformance:
        await run_conformance(api)
    if args.service_read:
        print("Checking the sandbox principal with the client-credentials grant")
        await scoped_read(api, issuer, ClientCredentials(
            os.environ["PLASMA_CLIENT_ID"], os.environ["PLASMA_CLIENT_SECRET"], scope="parts:read",
        ))
    if args.sandbox_resources:
        print("Checking writes with the dedicated DEV sandbox principal")
        credentials = ClientCredentials(
            os.environ["PLASMA_CLIENT_ID"], os.environ["PLASMA_CLIENT_SECRET"],
            scope="parts:read parts:write revisions:read revisions:write revisions:release work-instructions:write work-orders:read work-orders:write",
        )
        async with PlasmaClient(api, issuer, credentials, max_attempts=1) as client:
            await exercise_resources(client)
    if args.sandbox_import:
        credentials = ClientCredentials(
            os.environ["PLASMA_CLIENT_ID"], os.environ["PLASMA_CLIENT_SECRET"], scope="parts:read sync:read sync:write work-orders:write",
        )
        async with PlasmaClient(api, issuer, credentials, max_attempts=1) as client:
            await exercise_import(client, args.import_released_revision)
    if args.reconcile:
        reconcile_id = os.environ["PLASMA_RECONCILE_CLIENT_ID"]
        require(reconcile_id not in {os.environ.get("PLASMA_CLIENT_ID"), os.environ.get("PLASMA_OBSERVER_CLIENT_ID")},
                "The reconciliation writer must be a dedicated principal")
        writer = ClientCredentials(
            os.environ["PLASMA_RECONCILE_CLIENT_ID"], os.environ["PLASMA_RECONCILE_CLIENT_SECRET"],
            scope="parts:read parts:write sync:read sync:write",
        )
        observer = ClientCredentials(
            os.environ["PLASMA_OBSERVER_CLIENT_ID"], os.environ["PLASMA_OBSERVER_CLIENT_SECRET"],
            scope="parts:read sync:read",
        )
        async with (
            PlasmaClient(api, issuer, writer, max_attempts=1) as writer_client,
            PlasmaClient(api, issuer, observer, max_attempts=1) as observer_client,
        ):
            await exercise_reconciliation(writer_client, observer_client)
    if args.results_session:
        credentials = ClientCredentials(
            os.environ["PLASMA_RESULTS_CLIENT_ID"], os.environ["PLASMA_RESULTS_CLIENT_SECRET"],
            scope="results:read results:media sync:read" if args.require_evidence else "results:read sync:read",
        )
        async with PlasmaClient(api, issuer, credentials, max_attempts=1) as client:
            await exercise_results(client, args.results_session, args.expected_finality, args.require_evidence)
    if args.dispatch or args.release_request or args.rate_limit:
        credentials = ClientCredentials(os.environ["PLASMA_CLIENT_ID"], os.environ["PLASMA_CLIENT_SECRET"])
        if args.dispatch or args.release_request:
            async with PlasmaClient(api, issuer, credentials, max_attempts=1) as client:
                if args.dispatch:
                    order, operation, badge, serial = args.dispatch
                    await exercise_dispatch(client, UUID(order), UUID(operation), badge, serial)
                if args.release_request:
                    await exercise_release_request(client, args.release_request, web)
        if args.rate_limit:
            await exercise_rate_limit(api, issuer, credentials)
    if args.device_client:
        def approve(prompt: DevicePrompt) -> None:
            require(prompt.verification_uri == f"{web}/oauth/device", "Unexpected device approval URL")
            print(f"Approve this run at {prompt.verification_uri} using the code shown below.", flush=True)
            print(prompt.user_code, flush=True)

        print("Checking the DEV user with the device grant")
        await scoped_read(api, issuer, DeviceGrant(args.device_client, approve, scope="parts:read"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--infra", type=Path, required=True, help="Path to a current plasma-infra checkout")
    parser.add_argument("--conformance", action="store_true", help="Run the shared Python SDK conformance scenario on DEV")
    parser.add_argument("--service-read", action="store_true", help="Use a preprovisioned sandbox principal")
    parser.add_argument("--sandbox-resources", action="store_true", help="Write fixtures using a dedicated DEV sandbox principal")
    parser.add_argument("--sandbox-import", action="store_true", help="Import fixtures using a dedicated DEV sandbox principal")
    parser.add_argument("--import-released-revision", type=UUID, help="Released revision owned by the import source")
    parser.add_argument("--reconcile", action="store_true", help="Reconcile a fixture using a fresh dedicated source and observe it from a second source")
    parser.add_argument("--results-session", type=UUID, help="Read one dispatched test session and its feed entry")
    parser.add_argument("--expected-finality", choices=("provisional", "complete", "final"), default="provisional")
    parser.add_argument("--require-evidence", action="store_true", help="Require an evidence link on the dispatched fixture")
    parser.add_argument("--dispatch", nargs=4, metavar=("ORDER", "OPERATION", "BADGE", "SERIAL"),
                        help="Start and cancel a dispatch for a mapped DEV operator")
    parser.add_argument("--release-request", type=UUID, help="Create a signing request on a Plasma-owned draft")
    parser.add_argument("--rate-limit", action="store_true", help="Send bounded DEV reads until a dedicated principal is throttled")
    parser.add_argument("--device-client", help="Registered DEV public OAuth client ID")
    args = parser.parse_args()
    if args.sandbox_import and args.import_released_revision is None:
        parser.error("--sandbox-import requires --import-released-revision")
    if args.reconcile and (args.conformance or args.sandbox_resources or args.sandbox_import):
        parser.error("--reconcile needs a fresh source and must run separately from other writes")
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
