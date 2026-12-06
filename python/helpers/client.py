from collections.abc import AsyncIterator, Awaitable, Callable, Sequence
from dataclasses import dataclass, replace
from types import TracebackType
from typing import Generic, Protocol, TypeVar

import httpx
from kiota_abstractions.authentication.anonymous_authentication_provider import (
    AnonymousAuthenticationProvider,
)
from kiota_abstractions.base_request_configuration import RequestConfiguration
from kiota_http.httpx_request_adapter import HttpxRequestAdapter

from ..generated.plasma_client import PlasmaClient as GeneratedPlasmaClient
from ..generated.v1.parts.by_external_id.by_external_id_put_request_body import ByExternalIdPutRequestBody
from ..generated.v1.parts.by_external_id.by_external_id_put_response import ByExternalIdPutResponse
from ..generated.v1.parts.by_external_id.by_external_id_request_builder import ByExternalIdRequestBuilder
from ..generated.v1.parts.parts_get_response import PartsGetResponse
from ..generated.v1.parts.parts_get_response_data import PartsGetResponse_data
from ..generated.v1.parts.parts_request_builder import PartsRequestBuilder
from ..generated.v1.v1_request_builder import V1RequestBuilder
from ._http import _ApiAuth, _ETagCapture
from .auth import ClientCredentials, DeviceGrant, _TokenSession

T = TypeVar("T")
T_co = TypeVar("T_co", covariant=True)
PartsQuery = PartsRequestBuilder.PartsRequestBuilderGetQueryParameters


class _Page(Protocol[T_co]):
    @property
    def data(self) -> Sequence[T_co] | None: ...

    @property
    def next_cursor(self) -> str | None: ...

    @property
    def has_more(self) -> bool | None: ...


async def paginate(
    fetch_page: Callable[[str | None], Awaitable[_Page[T] | None]], *, cursor: str | None = None
) -> AsyncIterator[T]:
    seen = {cursor} if cursor else set()
    while (page := await fetch_page(cursor)) is not None:
        for item in page.data or ():
            yield item
        cursor = page.next_cursor
        if page.has_more is False or not cursor:
            return
        if cursor in seen:
            raise ValueError("Plasma returned a repeated paging cursor")
        seen.add(cursor)


@dataclass(frozen=True)
class Versioned(Generic[T_co]):
    value: T_co
    etag: str | None


class PlasmaClient:
    def __init__(
        self,
        base_url: str,
        token_issuer: str,
        credentials: ClientCredentials | DeviceGrant,
        *,
        max_attempts: int = 4,
        timeout: float = 30,
    ) -> None:
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        api_url = _base_url(base_url)
        issuer_url = _base_url(token_issuer)
        self._oauth = httpx.AsyncClient(base_url=issuer_url, timeout=timeout)
        self._auth = _ApiAuth(api_url, _TokenSession(credentials, self._oauth), max_attempts)
        self._http = httpx.AsyncClient(base_url=api_url, auth=self._auth, timeout=timeout)
        adapter = HttpxRequestAdapter(AnonymousAuthenticationProvider(), http_client=self._http)
        adapter.base_url = str(api_url).rstrip("/")
        self._generated = GeneratedPlasmaClient(adapter)

    @property
    def v1(self) -> V1RequestBuilder:
        return self._generated.v1

    async def __aenter__(self) -> "PlasmaClient":
        return self

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        try:
            await self._http.aclose()
        finally:
            await self._oauth.aclose()

    async def with_etag(self, operation: Callable[[], Awaitable[T]]) -> Versioned[T]:
        capture = _ETagCapture()
        scope = self._auth.etag.set(capture)
        try:
            return Versioned(await operation(), capture.value)
        finally:
            self._auth.etag.reset(scope)

    def iter_parts(self, query: PartsQuery | None = None) -> AsyncIterator[PartsGetResponse_data]:
        parameters = replace(query) if query is not None else PartsQuery()

        async def fetch(cursor: str | None) -> PartsGetResponse | None:
            return await self.v1.parts.get(
                RequestConfiguration(query_parameters=replace(parameters, cursor=cursor))
            )

        return paginate(fetch, cursor=parameters.cursor)

    async def upsert_part(
        self,
        external_id: str,
        body: ByExternalIdPutRequestBody,
        *,
        if_match: str | Versioned[object] | None = None,
        idempotency_key: str | None = None,
    ) -> Versioned[ByExternalIdPutResponse | None]:
        parameters = ByExternalIdRequestBuilder.ByExternalIdRequestBuilderPutQueryParameters(
            external_id=external_id
        )
        config = RequestConfiguration(query_parameters=parameters)
        if isinstance(if_match, Versioned):
            if if_match.etag is None:
                raise ValueError("The versioned response has no ETag")
            if_match = if_match.etag
        if if_match is not None:
            config.headers.add("If-Match", if_match)
        if idempotency_key is not None:
            config.headers.add("Idempotency-Key", idempotency_key)
        return await self.with_etag(lambda: self.v1.parts.by_external_id.put(body, config))


def _base_url(value: str) -> httpx.URL:
    url = httpx.URL(value)
    if url.scheme not in {"http", "https"} or not url.host or url.userinfo or url.query or url.fragment:
        raise ValueError("Expected an absolute HTTP(S) URL without credentials, query, or fragment")
    if url.scheme == "http" and url.host not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("The URL must use HTTPS unless the host is loopback")
    return url
