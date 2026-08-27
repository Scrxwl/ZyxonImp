from decimal import Decimal
from pathlib import Path

from app.crud import (
    create_product,
    delete_product,
    get_product,
    list_products,
    update_product,
)
from app.schemas import ProductCreate, ProductUpdate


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
