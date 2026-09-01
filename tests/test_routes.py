import re
from decimal import Decimal
from unittest.mock import AsyncMock

import httpx
import pytest
from fastapi.testclient import TestClient

import app.routers.exchange as exchange_router_module
import app.routers.imports as imports_router_module


def product_payload(
    name: str = "Teclado",
    quantity: int = 3,
    unit_cost_brl: str = "149.90",
    margin_percent: str = "30",
) -> dict[str, object]:
    return {
        "name": name,
        "quantity": quantity,
        "unit_cost_brl": unit_cost_brl,
        "margin_percent": margin_percent,
    }


def test_root_and_status_routes(client: TestClient) -> None:
    root_response = client.get("/")
    status_response = client.get("/status")

    assert root_response.status_code == 200
    assert root_response.headers["content-type"].startswith("text/html")
    assert "style.css?v=" in root_response.text
    assert "app.js?v=" in root_response.text
    assert status_response.status_code == 200
    assert status_response.json() == {"status": "ok"}


def test_dashboard_balances_stock_and_completed_sales(
    client: TestClient,
) -> None:
    product_id = client.post("/products", json=product_payload()).json()["id"]
    client.post(
        "/products",
        json=product_payload(
            name="Mouse",
            quantity=10,
            unit_cost_brl="50.00",
        ),
    )
    client.post(
        "/products",
        json=product_payload(
            name="Produto esgotado",
            quantity=0,
            unit_cost_brl="80.00",
        ),
    )
    client.post(
        "/sales",
        json={
            "product_id": product_id,
            "quantity": 1,
            "unit_sale_price_brl": "200.00",
        },
    )
    cancelled_sale_id = client.post(
        "/sales",
        json={
            "product_id": product_id,
            "quantity": 1,
            "unit_sale_price_brl": "250.00",
        },
    ).json()["id"]
    client.post(
        f"/sales/{cancelled_sale_id}/cancel",
        json={"cancellation_reason": "Venda duplicada"},
    )

    response = client.get("/")

    assert response.status_code == 200
    assert 'id="inventory-dashboard-panel"' in response.text
    assert 'id="sales-dashboard-panel"' in response.text
    assert re.search(
        r'id="dashboard-available-products".*?<strong>2</strong>',
        response.text,
        re.DOTALL,
    )
    assert 'id="dashboard-inventory-value"' in response.text
    assert "R$ 799,80" in response.text
    assert 'id="dashboard-revenue"' in response.text
    assert "R$ 200,00" in response.text
    assert 'id="dashboard-profit"' in response.text
    assert "R$ 50,10" in response.text
    assert "Produto mais vendido" in response.text
    assert "Teclado" in response.text
    assert "Concluída" in response.text
    assert "Cancelada" in response.text


@pytest.mark.parametrize("path", ["/estoque", "/vendas", "/calculadora"])
def test_page_routes_return_html(client: TestClient, path: str) -> None:
    response = client.get(path)

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")


def test_frontend_normalizes_decimal_comma_before_api_requests(
    client: TestClient,
) -> None:
    client.post("/products", json=product_payload())

    calculator_page = client.get("/calculadora")
    stock_page = client.get("/estoque")
    sales_page = client.get("/vendas")
    script = client.get("/static/js/app.js")

    assert calculator_page.text.count('inputmode="decimal"') == 5
    assert 'id="product-cost"' in stock_page.text
    assert 'inputmode="decimal"' in stock_page.text
    assert 'id="sale-unit-price"' in sales_page.text
    assert 'inputmode="decimal"' in sales_page.text
    assert "function normalizeDecimalInput" in script.text
    assert 'return trimmedValue.replace(",", ".")' in script.text
    assert "unit_sale_price_brl: normalizeDecimalInput" in script.text


def test_calculator_page_connects_import_calculation(
    client: TestClient,
) -> None:
    page_response = client.get("/calculadora")
    script_response = client.get("/static/js/app.js")

    assert page_response.status_code == 200
    assert 'id="product-currency"' in page_response.text
    assert 'id="product-amount"' in page_response.text
    assert 'id="freight-currency"' in page_response.text
    assert 'id="freight-amount"' in page_response.text
    assert 'id="taxes-brl"' in page_response.text
    assert 'id="other-costs-brl"' in page_response.text
    assert 'id="import-quantity"' in page_response.text
    assert 'id="calculator-margin"' in page_response.text
    assert 'id="calculator-result"' in page_response.text
    assert 'id="save-to-stock-form"' in page_response.text
    assert 'id="stock-product-name"' in page_response.text
    assert 'id="save-to-stock"' in page_response.text
    assert script_response.status_code == 200
    assert 'fetch("/imports/calculate"' in script_response.text
    assert 'fetch("/products"' in script_response.text


def test_sales_page_connects_create_and_cancel_actions(
    client: TestClient,
) -> None:
    client.post("/products", json=product_payload())

    page_response = client.get("/vendas")
    script_response = client.get("/static/js/app.js")

    assert page_response.status_code == 200
    assert 'id="sale-form"' in page_response.text
    assert 'id="sale-product"' in page_response.text
    assert 'id="sale-quantity"' in page_response.text
    assert 'id="sale-unit-price"' in page_response.text
    assert 'id="cancel-sale-dialog"' in page_response.text
    assert script_response.status_code == 200
    assert 'fetch("/sales"' in script_response.text
    assert "`/sales/${cancelSaleId.value}/cancel`" in script_response.text


def test_sales_page_shows_saved_sale_and_totals(
    client: TestClient,
) -> None:
    product_id = client.post("/products", json=product_payload()).json()["id"]
    client.post(
        "/sales",
        json={
            "product_id": product_id,
            "quantity": 2,
            "unit_sale_price_brl": "200.00",
        },
    )

    response = client.get("/vendas")

    assert response.status_code == 200
    assert "Teclado" in response.text
    assert "R$ 400,00" in response.text
    assert "R$ 100,20" in response.text
    assert "Concluída" in response.text
    assert "Cancelar" in response.text


def test_stock_page_shows_product_controls(client: TestClient) -> None:
    client.post("/products", json=product_payload())

    response = client.get("/estoque")

    assert response.status_code == 200
    assert "Adicionar produto" in response.text
    assert "Editar" in response.text
    assert "Excluir" in response.text
    assert "R$ 149,90" in response.text


def test_product_lifecycle_through_api(client: TestClient) -> None:
    create_response = client.post("/products", json=product_payload())
    assert create_response.status_code == 201
    product_id = create_response.json()["id"]

    get_response = client.get(f"/products/{product_id}")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Teclado"
    assert get_response.json()["unit_cost_brl"] == "149.90"

    list_response = client.get("/products")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1

    update_response = client.put(
        f"/products/{product_id}",
        json=product_payload(
            name="Teclado mecânico",
            quantity=7,
            unit_cost_brl="249.99",
            margin_percent="35",
        ),
    )
    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Teclado mecânico"
    assert update_response.json()["quantity"] == 7

    delete_response = client.delete(f"/products/{product_id}")
    assert delete_response.status_code == 200
    assert client.get(f"/products/{product_id}").status_code == 404


def test_product_routes_return_404_for_missing_id(client: TestClient) -> None:
    assert client.get("/products/999999").status_code == 404
    assert client.delete("/products/999999").status_code == 404
    assert client.put(
        "/products/999999",
        json=product_payload(),
    ).status_code == 404


def test_product_validation_rejects_negative_quantity(
    client: TestClient,
) -> None:
    response = client.post(
        "/products",
        json=product_payload(quantity=-1),
    )

    assert response.status_code == 422


def test_exchange_route_returns_conversion(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        exchange_router_module,
        "get_exchange_rate",
        AsyncMock(return_value=Decimal("5.10")),
    )

    response = client.get("/exchange/usd?amount=100")

    assert response.status_code == 200
    assert response.json() == {
        "source_currency": "USD",
        "target_currency": "BRL",
        "original_amount": "100",
        "exchange_rate": "5.10",
        "converted_amount_brl": "510.00",
    }


def test_exchange_route_returns_400_for_unsupported_currency(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        exchange_router_module,
        "get_exchange_rate",
        AsyncMock(side_effect=ValueError()),
    )

    response = client.get("/exchange/GBP?amount=100")

    assert response.status_code == 400
    assert "Moeda não suportada" in response.json()["detail"]


def test_exchange_route_returns_502_for_external_failure(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(
        exchange_router_module,
        "get_exchange_rate",
        AsyncMock(side_effect=httpx.ConnectError("offline")),
    )

    response = client.get("/exchange/USD?amount=100")

    assert response.status_code == 502
    assert response.json() == {
        "detail": "Conversão indisponível no momento"
    }


@pytest.mark.parametrize("amount", ["0", "-1"])
def test_exchange_route_rejects_non_positive_amount(
    client: TestClient, amount: str
) -> None:
    response = client.get(f"/exchange/USD?amount={amount}")

    assert response.status_code == 422


def test_pricing_route_returns_price_suggestion(
    client: TestClient,
) -> None:
    response = client.post(
        "/pricing/suggest",
        json={"cost_brl": "100.00", "margin_percent": "20"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "cost_brl": "100.00",
        "margin_percent": "20",
        "suggested_sale_price_brl": "125.00",
        "expected_profit_brl": "25.00",
    }


@pytest.mark.parametrize("margin_percent", ["-0.01", "100", "120"])
def test_pricing_route_rejects_invalid_margin(
    client: TestClient,
    margin_percent: str,
) -> None:
    response = client.post(
        "/pricing/suggest",
        json={"cost_brl": "100.00", "margin_percent": margin_percent},
    )

    assert response.status_code == 422


def import_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "product_currency": "USD",
        "product_amount": "100.00",
        "freight_currency": "BRL",
        "freight_amount": "100.00",
        "taxes_brl": "80.00",
        "other_costs_brl": "20.00",
        "quantity": 10,
        "margin_percent": "20",
    }
    payload.update(overrides)
    return payload


def test_import_route_calculates_brl_freight(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    exchange_rate_mock = AsyncMock(return_value=Decimal("5.20"))
    monkeypatch.setattr(
        imports_router_module,
        "get_exchange_rate",
        exchange_rate_mock,
    )

    response = client.post("/imports/calculate", json=import_payload())

    assert response.status_code == 200
    assert response.json() == {
        "product_currency": "USD",
        "product_amount": "100.00",
        "product_exchange_rate": "5.20",
        "product_cost_brl": "520.00",
        "freight_currency": "BRL",
        "freight_amount": "100.00",
        "freight_exchange_rate": None,
        "freight_cost_brl": "100.00",
        "taxes_brl": "80.00",
        "other_costs_brl": "20.00",
        "total_import_cost_brl": "720.00",
        "quantity": 10,
        "unit_cost_brl": "72.00",
        "margin_percent": "20",
        "suggested_sale_price_brl": "90.00",
        "expected_profit_per_unit_brl": "18.00",
        "projected_profit_brl": "180.00",
    }
    exchange_rate_mock.assert_awaited_once_with("USD")


def test_import_route_reuses_product_rate_for_same_freight_currency(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    exchange_rate_mock = AsyncMock(return_value=Decimal("5.20"))
    monkeypatch.setattr(
        imports_router_module,
        "get_exchange_rate",
        exchange_rate_mock,
    )

    response = client.post(
        "/imports/calculate",
        json=import_payload(
            freight_currency="USD",
            freight_amount="20.00",
            taxes_brl="0",
            other_costs_brl="0",
        ),
    )

    assert response.status_code == 200
    assert response.json()["freight_exchange_rate"] == "5.20"
    assert response.json()["freight_cost_brl"] == "104.00"
    exchange_rate_mock.assert_awaited_once_with("USD")


def test_import_route_fetches_another_rate_for_different_freight_currency(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    exchange_rate_mock = AsyncMock(
        side_effect=[Decimal("5.20"), Decimal("0.72")],
    )
    monkeypatch.setattr(
        imports_router_module,
        "get_exchange_rate",
        exchange_rate_mock,
    )

    response = client.post(
        "/imports/calculate",
        json=import_payload(
            freight_currency="CNY",
            freight_amount="100.00",
            taxes_brl="0",
            other_costs_brl="0",
        ),
    )

    assert response.status_code == 200
    assert response.json()["freight_exchange_rate"] == "0.72"
    assert response.json()["freight_cost_brl"] == "72.00"
    assert exchange_rate_mock.await_count == 2


@pytest.mark.parametrize(
    "overrides",
    [
        {"product_currency": "GBP"},
        {"product_amount": "0"},
        {"freight_amount": "-0.01"},
        {"quantity": 0},
        {"margin_percent": "100"},
    ],
)
def test_import_route_rejects_invalid_input(
    client: TestClient,
    overrides: dict[str, object],
) -> None:
    response = client.post(
        "/imports/calculate",
        json=import_payload(**overrides),
    )

    assert response.status_code == 422


def test_import_route_returns_502_when_exchange_service_fails(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        imports_router_module,
        "get_exchange_rate",
        AsyncMock(side_effect=httpx.ConnectError("offline")),
    )

    response = client.post("/imports/calculate", json=import_payload())

    assert response.status_code == 502
    assert response.json() == {
        "detail": "Não foi possível consultar a cotação"
    }


def test_import_result_can_be_saved_as_product(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        imports_router_module,
        "get_exchange_rate",
        AsyncMock(return_value=Decimal("5.20")),
    )
    calculation_response = client.post(
        "/imports/calculate",
        json=import_payload(),
    )
    calculation = calculation_response.json()

    create_response = client.post(
        "/products",
        json={
            "name": "Fone Bluetooth",
            "quantity": calculation["quantity"],
            "unit_cost_brl": calculation["unit_cost_brl"],
            "margin_percent": calculation["margin_percent"],
        },
    )

    assert calculation_response.status_code == 200
    assert create_response.status_code == 201
    product = client.get(f"/products/{create_response.json()['id']}").json()
    assert product["name"] == "Fone Bluetooth"
    assert product["quantity"] == 10
    assert product["unit_cost_brl"] == "72.00"
    assert Decimal(product["margin_percent"]) == Decimal("20")


def test_sale_lifecycle_through_api(client: TestClient) -> None:
    product_response = client.post("/products", json=product_payload())
    product_id = product_response.json()["id"]

    create_response = client.post(
        "/sales",
        json={
            "product_id": product_id,
            "quantity": 2,
            "unit_sale_price_brl": "200.00",
        },
    )

    assert create_response.status_code == 201
    created_sale = create_response.json()
    assert created_sale["product_name"] == "Teclado"
    assert created_sale["quantity"] == 2
    assert created_sale["unit_cost_brl"] == "149.90"
    assert created_sale["total_revenue_brl"] == "400.00"
    assert created_sale["profit_brl"] == "100.20"
    assert created_sale["status"] == "completed"
    assert client.get(f"/products/{product_id}").json()["quantity"] == 1

    list_response = client.get("/sales")
    assert list_response.status_code == 200
    assert [sale["id"] for sale in list_response.json()] == [
        created_sale["id"]
    ]

    cancel_response = client.post(
        f"/sales/{created_sale['id']}/cancel",
        json={"cancellation_reason": "Cliente desistiu"},
    )

    assert cancel_response.status_code == 200
    assert cancel_response.json()["status"] == "cancelled"
    assert cancel_response.json()["cancellation_reason"] == "Cliente desistiu"
    assert client.get(f"/products/{product_id}").json()["quantity"] == 3


def test_sale_routes_return_domain_errors(client: TestClient) -> None:
    missing_product_response = client.post(
        "/sales",
        json={
            "product_id": 999_999,
            "quantity": 1,
            "unit_sale_price_brl": "100.00",
        },
    )
    assert missing_product_response.status_code == 404

    product_response = client.post("/products", json=product_payload())
    product_id = product_response.json()["id"]
    insufficient_response = client.post(
        "/sales",
        json={
            "product_id": product_id,
            "quantity": 4,
            "unit_sale_price_brl": "200.00",
        },
    )
    assert insufficient_response.status_code == 409
    assert insufficient_response.json()["detail"] == "Estoque insuficiente"

    missing_sale_response = client.post(
        "/sales/999999/cancel",
        json={"cancellation_reason": "Venda incorreta"},
    )
    assert missing_sale_response.status_code == 404


def test_sale_cannot_be_cancelled_twice(client: TestClient) -> None:
    product_id = client.post("/products", json=product_payload()).json()["id"]
    sale_id = client.post(
        "/sales",
        json={
            "product_id": product_id,
            "quantity": 1,
            "unit_sale_price_brl": "200.00",
        },
    ).json()["id"]
    payload = {"cancellation_reason": "Venda duplicada"}

    assert client.post(f"/sales/{sale_id}/cancel", json=payload).status_code == 200
    second_response = client.post(f"/sales/{sale_id}/cancel", json=payload)

    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "Venda já está cancelada"


def test_sale_cancel_rejects_short_reason(client: TestClient) -> None:
    response = client.post(
        "/sales/1/cancel",
        json={"cancellation_reason": "no"},
    )

    assert response.status_code == 422


def test_product_with_sale_cannot_be_deleted_through_api(
    client: TestClient,
) -> None:
    product_id = client.post("/products", json=product_payload()).json()["id"]
    client.post(
        "/sales",
        json={
            "product_id": product_id,
            "quantity": 1,
            "unit_sale_price_brl": "200.00",
        },
    )

    response = client.delete(f"/products/{product_id}")

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "Produto com vendas não pode ser excluído"
    )
