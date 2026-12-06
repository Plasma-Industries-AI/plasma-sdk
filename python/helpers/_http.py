from asyncio import sleep
from collections.abc import AsyncGenerator
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from math import isfinite
from random import random
from uuid import uuid4

import httpx

from .auth import _TokenSession
from .errors import PlasmaApiError, _json_object


@dataclass
class _ETagCapture:
    value: str | None = None


class _ApiAuth(httpx.Auth):
    def __init__(self, base_url: httpx.URL, tokens: _TokenSession, max_attempts: int) -> None:
        self._origin = _origin(base_url)
        self._tokens = tokens
        self._max_attempts = max_attempts
        self.etag: ContextVar[_ETagCapture | None] = ContextVar("plasma_etag", default=None)

    async def async_auth_flow(
        self, request: httpx.Request
    ) -> AsyncGenerator[httpx.Request, httpx.Response]:
        if request.url.userinfo or _origin(request.url) != self._origin:
            raise ValueError("The request URL must use the configured Plasma API origin")

        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            if "Idempotency-Key" not in request.headers:
                request.headers["Idempotency-Key"] = str(uuid4())
            await request.aread()

        for attempt in range(1, self._max_attempts + 1):
            access = await self._tokens.access_token()
            request.headers["Authorization"] = f"Bearer {access}"
            response = yield request
            if attempt == self._max_attempts or not await _is_retryable(response):
                break
            await response.aread()
            await sleep(_retry_delay(response.headers.get("Retry-After"), attempt))

        if response.status_code == 401:
            self._tokens.invalidate(access)
        if response.is_error:
            await response.aread()
            raise PlasmaApiError._from_response(response)
        if (capture := self.etag.get()) is not None:
            capture.value = response.headers.get("ETag")


async def _is_retryable(response: httpx.Response) -> bool:
    if response.status_code == 409:
        await response.aread()
        return _json_object(response).get("code") == "revision_busy"
    return response.status_code == 429 or response.is_server_error


def _retry_delay(retry_after: str | None, attempt: int) -> float:
    if retry_after is not None:
        value = retry_after.strip()
        if value.isascii() and value.isdecimal() and isfinite(delay := float(value)):
            return delay
        try:
            retry_at = parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError):
            pass
        else:
            if retry_at.tzinfo is None:
                retry_at = retry_at.replace(tzinfo=timezone.utc)
            return max(0.0, (retry_at - datetime.now(timezone.utc)).total_seconds())
    return random() * (0.25 * 2 ** min(attempt - 1, 5))


def _origin(url: httpx.URL) -> tuple[str, str, int | None]:
    return url.scheme, url.host, url.port
