import sqlite3
from decimal import Decimal
from pathlib import Path

import pytest

from app.crud import (
    cancel_sale,
    create_product,
    create_sale,
    delete_product,
    get_product,
    list_products,
    list_sales,
    update_product,
)
from app.database import get_connection
from app.exceptions import SaleAlreadyCancelledError, SaleNotFoundError
from app.schemas import (
    ProductCreate,
    ProductUpdate,
    SaleCancelRequest,
    SaleCreate,
)


def make_product(name: str = "Mouse") -> ProductCreate:
    return ProductCreate(
        name=name,
        quantity=5,
        unit_cost_brl=Decimal("79.90"),
        margin_percent=Decimal("30"),
    )


def test_create_and_get_product(isolated_database: Path) -> None:
    product_id = create_product(make_product())

    product = get_product(product_id)

    assert product is not None
    assert product.id == product_id
    assert product.name == "Mouse"
    assert product.quantity == 5
    assert product.unit_cost_brl == Decimal("79.90")
    assert product.margin_percent == Decimal("30.0")


def test_list_products_orders_names_ignoring_case(
    isolated_database: Path,
) -> None:
    create_product(make_product("Zebra"))
    create_product(make_product("alpha"))

    products = list_products()

    assert [product.name for product in products] == ["alpha", "Zebra"]


def test_get_missing_product_returns_none(isolated_database: Path) -> None:
    assert get_product(999_999) is None


def test_update_product(isolated_database: Path) -> None:
    product_id = create_product(make_product())
    update = ProductUpdate(
        name="Mouse Gamer",
        quantity=8,
        unit_cost_brl=Decimal("129.99"),
        margin_percent=Decimal("25.5"),
    )

    updated = update_product(product_id, update)
    product = get_product(product_id)

    assert updated is True
    assert product is not None
    assert product.name == "Mouse Gamer"
    assert product.quantity == 8
    assert product.unit_cost_brl == Decimal("129.99")
    assert product.margin_percent == Decimal("25.5")


def test_update_missing_product_returns_false(isolated_database: Path) -> None:
    update = ProductUpdate(
        name="Produto inexistente",
        quantity=1,
        unit_cost_brl=Decimal("10.00"),
        margin_percent=Decimal("20"),
    )

    assert update_product(999_999, update) is False


def test_delete_product(isolated_database: Path) -> None:
    product_id = create_product(make_product())

    assert delete_product(product_id) is True
    assert get_product(product_id) is None
    assert delete_product(product_id) is False


def test_create_sale_registers_values_and_reduces_stock(
    isolated_database: Path,
) -> None:
    product_id = create_product(make_product())

    sale = create_sale(
        SaleCreate(
            product_id=product_id,
            quantity=2,
            unit_sale_price_brl=Decimal("100.00"),
        )
    )
    product = get_product(product_id)

    assert sale.product_id == product_id
    assert sale.product_name == "Mouse"
    assert sale.quantity == 2
    assert sale.unit_cost_brl == Decimal("79.90")
    assert sale.unit_sale_price_brl == Decimal("100.00")
    assert sale.total_revenue_brl == Decimal("200.00")
    assert sale.profit_brl == Decimal("40.20")
    assert sale.status == "completed"
    assert sale.cancelled_at is None
    assert sale.cancellation_reason is None
    assert product is not None
    assert product.quantity == 3


def test_create_sale_allows_loss(isolated_database: Path) -> None:
    product_id = create_product(make_product())

    sale = create_sale(
        SaleCreate(
            product_id=product_id,
            quantity=1,
            unit_sale_price_brl=Decimal("50.00"),
        )
    )

    assert sale.total_revenue_brl == Decimal("50.00")
    assert sale.profit_brl == Decimal("-29.90")


def test_create_sale_rejects_missing_product(
    isolated_database: Path,
) -> None:
    with pytest.raises(ValueError, match="Produto não encontrado"):
        create_sale(
            SaleCreate(
                product_id=999_999,
                quantity=1,
                unit_sale_price_brl=Decimal("100.00"),
            )
        )


def test_create_sale_rejects_insufficient_stock_without_changes(
    isolated_database: Path,
) -> None:
    product_id = create_product(make_product())

    with pytest.raises(ValueError, match="Estoque insuficiente"):
        create_sale(
            SaleCreate(
                product_id=product_id,
                quantity=6,
                unit_sale_price_brl=Decimal("100.00"),
            )
        )

    product = get_product(product_id)
    connection = get_connection()
    try:
        sale_count = connection.execute(
            "SELECT COUNT(*) FROM sales"
        ).fetchone()[0]
    finally:
        connection.close()

    assert product is not None
    assert product.quantity == 5
    assert sale_count == 0


def test_create_sale_rolls_back_stock_when_insert_fails(
    isolated_database: Path,
) -> None:
    product_id = create_product(make_product())
    connection = get_connection()
    try:
        connection.execute(
            """
            CREATE TRIGGER reject_sale_insert
            BEFORE INSERT ON sales
            BEGIN
                SELECT RAISE(ABORT, 'forced sale failure');
            END
            """
        )
        connection.commit()
    finally:
        connection.close()

    with pytest.raises(sqlite3.IntegrityError):
        create_sale(
            SaleCreate(
                product_id=product_id,
                quantity=2,
                unit_sale_price_brl=Decimal("100.00"),
            )
        )

    product = get_product(product_id)

    assert product is not None
    assert product.quantity == 5


def test_list_sales_returns_empty_list(
    isolated_database: Path,
) -> None:
    assert list_sales() == []


def test_list_sales_returns_most_recent_first(
    isolated_database: Path,
) -> None:
    first_product_id = create_product(make_product("Mouse"))
    second_product_id = create_product(make_product("Teclado"))
    first_sale = create_sale(
        SaleCreate(
            product_id=first_product_id,
            quantity=1,
            unit_sale_price_brl=Decimal("100.00"),
        )
    )
    second_sale = create_sale(
        SaleCreate(
            product_id=second_product_id,
            quantity=2,
            unit_sale_price_brl=Decimal("120.00"),
        )
    )

    sales = list_sales()

    assert [sale.id for sale in sales] == [second_sale.id, first_sale.id]
    assert sales[0].product_name == "Teclado"
    assert sales[0].total_revenue_brl == Decimal("240.00")


def test_cancel_sale_restores_stock_and_preserves_history(
    isolated_database: Path,
) -> None:
    product_id = create_product(make_product())
    created_sale = create_sale(
        SaleCreate(
            product_id=product_id,
            quantity=2,
            unit_sale_price_brl=Decimal("100.00"),
        )
    )

    cancelled_sale = cancel_sale(
        created_sale.id,
        SaleCancelRequest(cancellation_reason="Cliente desistiu"),
    )
    product = get_product(product_id)

    assert cancelled_sale.status == "cancelled"
    assert cancelled_sale.cancelled_at is not None
    assert cancelled_sale.cancellation_reason == "Cliente desistiu"
    assert product is not None
    assert product.quantity == 5
    assert list_sales()[0].status == "cancelled"


def test_cancel_sale_rejects_missing_sale(
    isolated_database: Path,
) -> None:
    with pytest.raises(SaleNotFoundError, match="Venda não encontrada"):
        cancel_sale(
            999_999,
            SaleCancelRequest(cancellation_reason="Venda incorreta"),
        )


def test_cancel_sale_cannot_restore_stock_twice(
    isolated_database: Path,
) -> None:
    product_id = create_product(make_product())
    sale = create_sale(
        SaleCreate(
            product_id=product_id,
            quantity=2,
            unit_sale_price_brl=Decimal("100.00"),
        )
    )
    cancellation = SaleCancelRequest(cancellation_reason="Venda duplicada")
    cancel_sale(sale.id, cancellation)

    with pytest.raises(
        SaleAlreadyCancelledError,
        match="Venda já está cancelada",
    ):
        cancel_sale(sale.id, cancellation)

    product = get_product(product_id)
    assert product is not None
    assert product.quantity == 5


def test_cancel_sale_rolls_back_when_stock_restore_fails(
    isolated_database: Path,
) -> None:
    product_id = create_product(make_product())
    sale = create_sale(
        SaleCreate(
            product_id=product_id,
            quantity=2,
            unit_sale_price_brl=Decimal("100.00"),
        )
    )
    connection = get_connection()
    try:
        connection.execute(
            """
            CREATE TRIGGER reject_stock_restore
            BEFORE UPDATE OF quantity ON products
            WHEN NEW.quantity > OLD.quantity
            BEGIN
                SELECT RAISE(ABORT, 'forced stock restore failure');
            END
            """
        )
        connection.commit()
    finally:
        connection.close()

    with pytest.raises(sqlite3.IntegrityError):
        cancel_sale(
            sale.id,
            SaleCancelRequest(cancellation_reason="Venda incorreta"),
        )

    stored_sale = list_sales()[0]
    product = get_product(product_id)
    assert stored_sale.status == "completed"
    assert stored_sale.cancelled_at is None
    assert product is not None
    assert product.quantity == 3
