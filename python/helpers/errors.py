from typing import Any

import httpx


class PlasmaApiError(Exception):
    def __init__(
        self,
        status: int,
        code: str | None,
        message: str,
        *,
        request_id: str | None = None,
        violations: list[dict[str, Any]] | None = None,
        positions: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.code = code
        self.request_id = request_id
        self.violations = violations if violations is not None else []
        self.positions = positions if positions is not None else []

    @classmethod
    def _from_response(cls, response: httpx.Response, *, oauth: bool = False) -> "PlasmaApiError":
        body = _json_object(response)
        error = _string(body.get("error"))
        return cls(
            response.status_code,
            error if oauth else _string(body.get("code")),
            error or f"Plasma returned HTTP {response.status_code}",
            request_id=_string(body.get("request_id")) or response.headers.get("X-Request-Id"),
            violations=_objects(body.get("violations")),
            positions=_objects(body.get("positions")),
        )


def _json_object(response: httpx.Response) -> dict[str, Any]:
    try:
        payload = response.json()
    except ValueError:
        return {}
    return payload if isinstance(payload, dict) else {}


def _string(value: object) -> str | None:
    return value if isinstance(value, str) and value else None


def _objects(value: object) -> list[dict[str, Any]]:
    return [entry for entry in value if isinstance(entry, dict)] if isinstance(value, list) else []
