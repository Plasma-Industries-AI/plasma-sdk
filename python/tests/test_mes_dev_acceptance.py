import asyncio
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest


def load_acceptance_script():
    path = Path(__file__).resolve().parents[2] / "examples" / "acceptance" / "mes_dev.py"
    spec = importlib.util.spec_from_file_location("mes_dev", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("remaining", ["0", "1"])
def test_rate_limit_validates_an_already_throttled_principal(monkeypatch, capsys, remaining):
    mes_dev = load_acceptance_script()
    calls = []

    def respond(request):
        calls.append(request.url.path)
        if request.url.path == "/oauth/token":
            return httpx.Response(200, json={"access_token": "test-token"})
        return httpx.Response(
            429,
            headers={"RateLimit-Limit": "600", "RateLimit-Remaining": remaining, "Retry-After": "2"},
            json={"code": "rate_limited", "request_id": "test-request"},
        )

    transport = httpx.MockTransport(respond)
    monkeypatch.setattr(
        mes_dev, "httpx", SimpleNamespace(AsyncClient=lambda **kwargs: httpx.AsyncClient(transport=transport, **kwargs)),
    )
    run = mes_dev.exercise_rate_limit(
        "https://api.invalid", "https://issuer.invalid", mes_dev.ClientCredentials("client", "secret"),
    )

    if remaining == "0":
        asyncio.run(run)
        assert "request_id=test-request" in capsys.readouterr().out
    else:
        with pytest.raises(RuntimeError, match="Unexpected throttle budget"):
            asyncio.run(run)
    assert calls == ["/oauth/token", "/v1/parts"]
