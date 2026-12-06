from asyncio import Lock, sleep
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from time import monotonic
from typing import Any

import httpx

from .errors import PlasmaApiError, _json_object, _string


@dataclass(frozen=True)
class ClientCredentials:
    client_id: str
    client_secret: str = field(repr=False)
    scope: str | None = None

    async def _issue(self, http: httpx.AsyncClient, refresh_token: str | None) -> dict[str, Any]:
        return await _post_form(
            http,
            "oauth/token",
            {
                **_client_form(self.client_id, self.scope),
                "grant_type": "client_credentials",
                "client_secret": self.client_secret,
            },
        )


@dataclass(frozen=True)
class DevicePrompt:
    user_code: str
    verification_uri: str
    verification_uri_complete: str | None


@dataclass(frozen=True)
class DeviceGrant:
    client_id: str
    on_prompt: Callable[[DevicePrompt], None]
    scope: str | None = None

    async def _issue(self, http: httpx.AsyncClient, refresh_token: str | None) -> dict[str, Any]:
        if refresh_token is not None:
            return await _post_form(http, "oauth/token", {
                "grant_type": "refresh_token",
                "client_id": self.client_id,
                "refresh_token": refresh_token,
            })

        authorization = await _post_form(
            http, "oauth/device_authorization", _client_form(self.client_id, self.scope)
        )
        expires_at = monotonic() + _positive_seconds(authorization, "expires_in")
        interval = _positive_seconds(authorization, "interval", default=5)
        device_code = _required_string(authorization, "device_code")
        self.on_prompt(DevicePrompt(
            user_code=_required_string(authorization, "user_code"),
            verification_uri=_required_string(authorization, "verification_uri"),
            verification_uri_complete=_string(authorization.get("verification_uri_complete")),
        ))
        return await self._poll(http, device_code, expires_at, interval)

    async def _poll(
        self, http: httpx.AsyncClient, device_code: str, expires_at: float, interval: int
    ) -> dict[str, Any]:
        form = {
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
            "client_id": self.client_id,
            "device_code": device_code,
        }
        while (remaining := expires_at - monotonic()) > 0:
            await sleep(min(interval, remaining))
            if monotonic() >= expires_at:
                break
            try:
                return await _post_form(http, "oauth/token", form)
            except PlasmaApiError as error:
                if error.code == "slow_down":
                    interval += 5
                elif error.code != "authorization_pending":
                    raise
        raise PlasmaApiError(400, "expired_token", "Device authorization expired")


@dataclass(frozen=True)
class _Token:
    access: str = field(repr=False)
    refresh: str | None = field(repr=False)
    renew_at: float


class _TokenSession:
    def __init__(self, provider: ClientCredentials | DeviceGrant, http: httpx.AsyncClient) -> None:
        self._provider = provider
        self._http = http
        self._token: _Token | None = None
        self._lock = Lock()

    async def access_token(self) -> str:
        async with self._lock:
            if self._token is None or monotonic() >= self._token.renew_at:
                refresh = self._token.refresh if self._token is not None else None
                self._token = await self._renew(refresh)
            return self._token.access

    def invalidate(self, access: str) -> None:
        if self._token is not None and self._token.access == access:
            self._token = replace(self._token, renew_at=float("-inf"))

    async def _renew(self, refresh: str | None) -> _Token:
        try:
            issued = await self._provider._issue(self._http, refresh)
        except PlasmaApiError as error:
            if refresh is None or error.code != "invalid_grant":
                raise
            self._token = None
            refresh = None
            issued = await self._provider._issue(self._http, None)
        lifetime = _positive_seconds(issued, "expires_in")
        return _Token(
            access=_required_string(issued, "access_token"),
            refresh=_string(issued.get("refresh_token")) or refresh,
            renew_at=monotonic() + lifetime - min(30, lifetime / 10),
        )


async def _post_form(
    http: httpx.AsyncClient, path: str, form: dict[str, str]
) -> dict[str, Any]:
    response = await http.post(path, data=form)
    if not response.is_success:
        raise PlasmaApiError._from_response(response, oauth=True)
    return _json_object(response)


def _client_form(client_id: str, scope: str | None) -> dict[str, str]:
    return {"client_id": client_id} if scope is None else {"client_id": client_id, "scope": scope}


def _required_string(payload: dict[str, Any], key: str) -> str:
    value = _string(payload.get(key))
    if value is None:
        raise PlasmaApiError(200, "invalid_oauth_response", f"Invalid OAuth response field: {key}")
    return value


def _positive_seconds(payload: dict[str, Any], key: str, *, default: int | None = None) -> int:
    value = payload.get(key, default)
    if type(value) is not int or value <= 0:
        raise PlasmaApiError(200, "invalid_oauth_response", f"Invalid OAuth response field: {key}")
    return value
