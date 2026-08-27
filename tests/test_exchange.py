import asyncio
from collections.abc import Mapping
from decimal import Decimal
from typing import Any

import httpx
import pytest

from app.services import exchange


class FakeResponse:
    def __init__(
        self,
        payload: Mapping[str, Any],
        error: httpx.HTTPError | None = None,
    ) -> None:
        self.payload = payload
        self.error = error
        self.status_checked = False

    def raise_for_status(self) -> None:
        self.status_checked = True
        if self.error is not None:
            raise self.error

    def json(self) -> Mapping[str, Any]:
        return self.payload


class FakeAsyncClient:
    def __init__(
        self,
        response: FakeResponse,
        calls: list[tuple[str, float]],
    ) -> None:
        self.response = response
        self.calls = calls

    async def __aenter__(self) -> "FakeAsyncClient":
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def get(self, url: str, timeout: float) -> FakeResponse:
        self.calls.append((url, timeout))
        return self.response


def test_get_exchange_rate_normalizes_currency_and_reads_ask(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[str, float]] = []
    response = FakeResponse({"USDBRL": {"ask": "5.1591"}})
    monkeypatch.setattr(
        exchange.httpx,
        "AsyncClient",
        lambda: FakeAsyncClient(response, calls),
    )

    rate = asyncio.run(exchange.get_exchange_rate(" usd "))

    assert rate == Decimal("5.1591")
    assert calls == [(f"{exchange.BASE}/USD-BRL", 10.0)]
    assert response.status_checked is True


def test_get_exchange_rate_rejects_unsupported_currency() -> None:
    with pytest.raises(ValueError):
        asyncio.run(exchange.get_exchange_rate("GBP"))


def test_get_exchange_rate_propagates_http_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = httpx.Request("GET", f"{exchange.BASE}/USD-BRL")
    external_response = httpx.Response(503, request=request)
    error = httpx.HTTPStatusError(
        "External service unavailable",
        request=request,
        response=external_response,
    )
    fake_response = FakeResponse({}, error=error)
    monkeypatch.setattr(
        exchange.httpx,
        "AsyncClient",
        lambda: FakeAsyncClient(fake_response, []),
    )

    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(exchange.get_exchange_rate("USD"))
