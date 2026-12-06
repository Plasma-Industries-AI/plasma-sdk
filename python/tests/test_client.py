import asyncio
import json
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import parse_qs, urlsplit
from uuid import UUID

import pytest
from kiota_abstractions.base_request_configuration import RequestConfiguration

from python.generated.v1.changes.changes_request_builder import ChangesRequestBuilder
from python.generated.v1.parts.by_external_id.by_external_id_put_request_body import (
    ByExternalIdPutRequestBody,
)
from python.generated.v1.parts.parts_request_builder import PartsRequestBuilder
from python.helpers import ClientCredentials, DeviceGrant, PlasmaApiError, PlasmaClient, paginate
from python.helpers import _http, auth


PART_ID = UUID("920c47fd-3e62-4d76-bae7-2d0b6ce3f408")


@dataclass(frozen=True)
class Reply:
    status: int = 200
    payload: object = None
    headers: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class RecordedRequest:
    method: str
    target: str
    headers: dict[str, str]
    body: bytes

    @property
    def form(self):
        return parse_qs(self.body.decode())

    @property
    def query(self):
        return parse_qs(urlsplit(self.target).query)


@dataclass
class Stub:
    url: str
    replies: deque[Reply]
    requests: list[RecordedRequest]

    def enqueue(self, *replies: Reply) -> None:
        self.replies.extend(replies)


@pytest.fixture
def stub_factory():
    servers = []

    def start():
        replies = deque()
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def do_request(self):
                request = RecordedRequest(
                    self.command,
                    self.path,
                    {key.lower(): value for key, value in self.headers.items()},
                    self.rfile.read(int(self.headers.get("Content-Length", "0"))),
                )
                requests.append(request)
                reply = replies.popleft() if replies else Reply(418, {"error": "unexpected request"})
                payload = json.dumps(reply.payload).encode()
                self.send_response(reply.status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                for name, value in reply.headers.items():
                    self.send_header(name, value)
                self.end_headers()
                self.wfile.write(payload)

            do_GET = do_PUT = do_POST = do_request

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        thread.start()
        servers.append((server, thread))
        return Stub(f"http://127.0.0.1:{server.server_port}", replies, requests)

    yield start

    for server, thread in servers:
        server.shutdown()
        thread.join()
        server.server_close()


@pytest.fixture
def stub(stub_factory):
    return stub_factory()


@pytest.fixture
def clock(monkeypatch):
    class Clock:
        now = 0.0
        delays = []

        async def sleep(self, delay):
            self.delays.append(delay)
            self.now += delay

    clock = Clock()

    class FixedDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2030, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=clock.now)

    monkeypatch.setattr(_http, "datetime", FixedDateTime)
    monkeypatch.setattr(auth, "monotonic", lambda: clock.now)
    monkeypatch.setattr(auth, "sleep", clock.sleep)
    monkeypatch.setattr(_http, "sleep", clock.sleep)
    monkeypatch.setattr(_http, "random", lambda: 0.5)
    return clock


def token(access="access-1", refresh=None):
    payload = {"access_token": access, "token_type": "Bearer", "expires_in": 60}
    if refresh is not None:
        payload["refresh_token"] = refresh
    return Reply(payload=payload)


def credentials():
    return ClientCredentials("mes-client", "stub-credential", scope="parts:read parts:write")


def part(name="Bracket"):
    return {"id": str(PART_ID), "name": name, "part_number": "B-01"}


def test_generated_quickstart_lists_all_parts_and_upserts(stub_factory):
    issuer = stub_factory()
    api = stub_factory()
    issuer.enqueue(token())
    api.enqueue(
        Reply(payload={"data": [part()], "next_cursor": "opaque +/=", "has_more": True}),
        Reply(payload={"data": [], "next_cursor": "final", "has_more": True}),
        Reply(payload={"data": [part("Frame")], "next_cursor": None, "has_more": False}),
        Reply(201, part(), {"ETag": '"v1"'}),
    )

    async def run():
        async with PlasmaClient(api.url + "/api", issuer.url + "/issuer", credentials()) as client:
            query = PartsRequestBuilder.PartsRequestBuilderGetQueryParameters(
                part_number="B-01", limit=1
            )
            parts = [record.name async for record in client.iter_parts(query)]
            created = await client.upsert_part("MES /+# é", ByExternalIdPutRequestBody(name="Bracket"))
        assert parts == ["Bracket", "Frame"]
        assert created.value.name == "Bracket"
        assert created.etag == '"v1"'

    asyncio.run(run())

    issued, = issuer.requests
    assert issued.target == "/issuer/oauth/token"
    assert issued.form == {
        "client_id": ["mes-client"],
        "client_secret": ["stub-credential"],
        "grant_type": ["client_credentials"],
        "scope": ["parts:read parts:write"],
    }
    first, empty, last, write = api.requests
    filters = {"part_number": ["B-01"], "limit": ["1"]}
    assert urlsplit(first.target).path == "/api/v1/parts"
    assert first.query == filters
    assert empty.query == {**filters, "cursor": ["opaque +/="]}
    assert last.query == {**filters, "cursor": ["final"]}
    assert all(request.headers["authorization"] == "Bearer access-1" for request in api.requests)
    assert "idempotency-key" not in first.headers
    assert write.method == "PUT"
    assert write.target.startswith("/api/v1/parts/by-external-id?")
    assert write.query == {"external_id": ["MES /+# é"]}
    assert json.loads(write.body) == {"name": "Bracket"}
    assert UUID(write.headers["idempotency-key"]).version == 4
    assert "if-match" not in write.headers



def test_generic_pagination_stops_on_change_feed_checkpoint(stub):
    stub.enqueue(token(), Reply(payload={"data": [], "next_cursor": "checkpoint", "has_more": False}))

    async def run():
        async with PlasmaClient(stub.url, stub.url, credentials()) as client:
            async def fetch(cursor):
                query = ChangesRequestBuilder.ChangesRequestBuilderGetQueryParameters(cursor=cursor)
                return await client.v1.changes.get(RequestConfiguration(query_parameters=query))

            assert [change async for change in paginate(fetch, cursor="checkpoint")] == []

    asyncio.run(run())
    assert [request.target for request in stub.requests] == [
        "/oauth/token", "/v1/changes?cursor=checkpoint"
    ]


def test_client_credentials_cache_reacquires_expiring_token(stub, clock):
    stub.enqueue(token(), Reply(payload={}), token("access-2"), Reply(payload={}))

    async def run():
        async with PlasmaClient(stub.url, stub.url, credentials()) as client:
            await client.v1.ping.get()
            clock.now = 59
            await client.v1.ping.get()

    asyncio.run(run())

    assert [request.target for request in stub.requests] == ["/oauth/token", "/v1/ping"] * 2
    assert stub.requests[0].form == stub.requests[2].form
    assert stub.requests[1].headers["authorization"] == "Bearer access-1"
    assert stub.requests[3].headers["authorization"] == "Bearer access-2"


def device_authorization():
    return Reply(payload={
        "device_code": "device",
        "user_code": "TEST-CODE",
        "verification_uri": "https://login.example.test/device",
        "verification_uri_complete": "https://login.example.test/device?code=TEST-CODE",
        "expires_in": 80,
        "interval": 2,
    })


@pytest.mark.parametrize("rotated_refresh", [None, "refresh-2"])
def test_device_polls_and_rotates_the_refresh_token_across_concurrent_requests(stub, clock, rotated_refresh):
    stub.enqueue(
        device_authorization(),
        Reply(400, {"error": "authorization_pending"}),
        Reply(400, {"error": "slow_down"}),
        token(refresh="refresh-1"),
        Reply(payload={}),
        token("access-2", rotated_refresh),
        Reply(payload={}),
        Reply(payload={}),
        token("access-3", "refresh-3"),
        Reply(payload={}),
        Reply(400, {"error": "invalid_grant"}),
        device_authorization(),
        token("access-4", "refresh-4"),
        Reply(payload={}),
        Reply(503, {"error": "temporarily_unavailable"}),
    )
    prompts = []

    async def run():
        async with PlasmaClient(stub.url, stub.url, DeviceGrant("public", prompts.append)) as client:
            await client.v1.ping.get()
            clock.now += 60
            await asyncio.gather(client.v1.ping.get(), client.v1.ping.get())
            for _ in range(2):
                clock.now += 60
                await client.v1.ping.get()
            clock.now += 60
            with pytest.raises(PlasmaApiError) as caught:
                await client.v1.ping.get()
            assert caught.value.code == "temporarily_unavailable"

    asyncio.run(run())

    prompt, renewed_prompt = prompts
    assert prompt == renewed_prompt
    assert prompt.user_code == "TEST-CODE"
    assert prompt.verification_uri == "https://login.example.test/device"
    assert prompt.verification_uri_complete.endswith("?code=TEST-CODE")
    assert clock.delays == [2, 2, 7, 2]
    starts = [request for request in stub.requests if request.target == "/oauth/device_authorization"]
    assert [request.form for request in starts] == [{"client_id": ["public"]}] * 2
    exchanges = [request.form for request in stub.requests if request.target == "/oauth/token"]
    assert [form for form in exchanges if "device_code" in form] == [{
        "grant_type": ["urn:ietf:params:oauth:grant-type:device_code"],
        "client_id": ["public"],
        "device_code": ["device"],
    }] * 4
    assert [form for form in exchanges if "refresh_token" in form] == [
        {"grant_type": ["refresh_token"], "client_id": ["public"], "refresh_token": [refresh]}
        for refresh in ["refresh-1", rotated_refresh or "refresh-1", "refresh-3", "refresh-4"]
    ]
    assert [request.headers["authorization"] for request in stub.requests if request.method == "GET"] == [
        "Bearer access-1", "Bearer access-2", "Bearer access-2", "Bearer access-3", "Bearer access-4"
    ]


def test_device_poll_stops_at_expiry_without_sending_another_request(stub, clock):
    stub.enqueue(Reply(payload={
        "device_code": "device",
        "user_code": "TEST-CODE",
        "verification_uri": "https://login.example.test/device",
        "expires_in": 3,
        "interval": 2,
    }), Reply(400, {"error": "authorization_pending"}))
    prompts = []

    async def run():
        async with PlasmaClient(stub.url, stub.url, DeviceGrant("public", prompts.append)) as client:
            with pytest.raises(PlasmaApiError) as caught:
                await client.v1.ping.get()
        assert caught.value.code == "expired_token"

    asyncio.run(run())
    assert len(prompts) == 1
    assert clock.delays == [2, 1]
    assert [request.target for request in stub.requests] == [
        "/oauth/device_authorization", "/oauth/token"
    ]


@pytest.mark.parametrize("supplied_key", [None, "caller-request-1"])
@pytest.mark.parametrize(("retry_date", "date_delay"), [
    ("Sat, 01 Jan 2000 00:00:00 GMT", 0.0),
    ("Tue, 01 Jan 2030 00:00:09 GMT", 7.0),
])
def test_retries_replay_one_key_and_body_for_all_retryable_statuses(
    stub, clock, supplied_key, retry_date, date_delay
):
    stub.enqueue(
        token(),
        Reply(429, {"code": "rate_limited"}, {"Retry-After": "2"}),
        Reply(503, {"code": "service_unavailable"}, {"Retry-After": retry_date}),
        Reply(409, {"code": "revision_busy"}),
        Reply(201, part()),
        Reply(201, part()),
    )

    async def run():
        async with PlasmaClient(stub.url, stub.url, credentials()) as client:
            body = ByExternalIdPutRequestBody(name="Bracket")
            await client.upsert_part("MES:1", body, idempotency_key=supplied_key)
            await client.upsert_part("MES:2", body)

    asyncio.run(run())

    writes = stub.requests[1:]
    first_key = writes[0].headers["idempotency-key"]
    if supplied_key is None:
        assert UUID(first_key).version == 4
    else:
        assert first_key == supplied_key
    assert [write.headers["idempotency-key"] for write in writes[:4]] == [first_key] * 4
    assert [write.body for write in writes[:4]] == [writes[0].body] * 4
    assert writes[4].headers["idempotency-key"] != first_key
    assert clock.delays == [2.0, date_delay, 0.5]


@pytest.mark.parametrize(("status", "code"), [
    (400, "invalid_request"),
    (401, "unauthorized"),
    (403, "forbidden"),
    (409, "record_externally_owned"),
    (412, "precondition_failed"),
    (422, "invalid_component"),
    (428, "precondition_required"),
])
def test_other_4xx_remain_typed_and_are_never_retried(stub, status, code):
    violations = [{"field": "name", "message": "name is required"}]
    positions = [{"position": 1, "component_part_id": str(PART_ID), "reason": "archived"}]
    stub.enqueue(
        token(),
        Reply(status, {"error": "write refused", "code": code, "violations": violations,
                       "positions": positions}, {
            "X-Request-Id": "stub-request", "WWW-Authenticate": 'Bearer claims="retry-me"'
        }),
    )

    async def run():
        async with PlasmaClient(stub.url, stub.url, credentials()) as client:
            with pytest.raises(PlasmaApiError) as caught:
                await client.upsert_part("MES:1", ByExternalIdPutRequestBody(name="Bracket"))
        error = caught.value
        assert (error.status, error.code, error.request_id, str(error)) == (
            status, code, "stub-request", "write refused"
        )
        assert error.violations == violations
        assert error.positions == positions

    asyncio.run(run())
    assert len(stub.requests) == 2


def test_retry_exhaustion_returns_the_final_error(stub, clock):
    stub.enqueue(
        token(),
        Reply(503, {"code": "first_failure"}, {"Retry-After": "malformed"}),
        Reply(500, {"code": "final_failure", "request_id": "body-id"}, {"X-Request-Id": "header-id"}),
    )

    async def run():
        async with PlasmaClient(stub.url, stub.url, credentials(), max_attempts=2) as client:
            with pytest.raises(PlasmaApiError) as caught:
                await client.v1.ping.get()
        assert (caught.value.status, caught.value.code, caught.value.request_id) == (
            500, "final_failure", "body-id"
        )

    asyncio.run(run())
    assert len(stub.requests) == 3
    assert clock.delays == [0.125]


def test_captured_etag_is_forwarded_verbatim_on_update(stub):
    stub.enqueue(token(), Reply(payload=part(), headers={"ETag": '"read-version"'}),
                 Reply(payload=part("Updated"), headers={"ETag": '"new-version"'}))

    async def run():
        async with PlasmaClient(stub.url, stub.url, credentials()) as client:
            current = await client.with_etag(client.v1.parts.by_id(PART_ID).get)
            updated = await client.upsert_part(
                "MES:1", ByExternalIdPutRequestBody(name="Updated"), if_match=current
            )
        assert current.etag == '"read-version"'
        assert updated.etag == '"new-version"'
        assert updated.value.name == "Updated"

    asyncio.run(run())
    assert stub.requests[1].target == f"/v1/parts/{PART_ID}"
    assert stub.requests[2].headers["if-match"] == '"read-version"'


def test_off_origin_raw_url_never_receives_a_token(stub_factory):
    api = stub_factory()
    other = stub_factory()

    async def run():
        async with PlasmaClient(api.url, api.url, credentials()) as client:
            with pytest.raises(ValueError, match="API origin"):
                await client.v1.parts.with_url(f"{other.url}/v1/parts").get()

    asyncio.run(run())
    assert api.requests == other.requests == []


def test_unauthorized_invalidates_token_without_retrying_the_call(stub):
    stub.enqueue(token(), Reply(401, {"code": "unauthorized"}), token("access-2"), Reply(payload={}))

    async def run():
        async with PlasmaClient(stub.url, stub.url, credentials()) as client:
            with pytest.raises(PlasmaApiError) as caught:
                await client.v1.ping.get()
            assert caught.value.status == 401
            await client.v1.ping.get()

    asyncio.run(run())

    assert [request.target for request in stub.requests] == ["/oauth/token", "/v1/ping"] * 2
    assert stub.requests[1].headers["authorization"] == "Bearer access-1"
    assert stub.requests[3].headers["authorization"] == "Bearer access-2"


@pytest.mark.parametrize("urls", [
    ("http://api.example.test", "https://issuer.example.test"),
    ("https://api.example.test", "http://issuer.example.test"),
])
def test_only_loopback_accepts_cleartext(urls):
    with pytest.raises(ValueError, match="HTTPS"):
        PlasmaClient(*urls, credentials())
