from decimal import Decimal

import pytest

from app.services.sales import calculate_sale_totals


def test_calculate_sale_totals_with_profit() -> None:
    revenue, total_cost, profit = calculate_sale_totals(
        unit_cost_brl=Decimal("72.00"),
        unit_sale_price_brl=Decimal("90.00"),
        quantity=2,
    )

    assert revenue == Decimal("180.00")
    assert total_cost == Decimal("144.00")
    assert profit == Decimal("36.00")


def test_calculate_sale_totals_allows_loss() -> None:
    revenue, total_cost, profit = calculate_sale_totals(
        unit_cost_brl=Decimal("100.00"),
        unit_sale_price_brl=Decimal("80.00"),
        quantity=3,
    )

    assert revenue == Decimal("240.00")
    assert total_cost == Decimal("300.00")
    assert profit == Decimal("-60.00")


def test_calculate_sale_totals_allows_zero_cost() -> None:
    revenue, total_cost, profit = calculate_sale_totals(
        unit_cost_brl=Decimal("0"),
        unit_sale_price_brl=Decimal("15.00"),
        quantity=2,
    )

    assert revenue == Decimal("30.00")
    assert total_cost == Decimal("0.00")
    assert profit == Decimal("30.00")


def test_calculate_sale_totals_rounds_half_up() -> None:
    revenue, total_cost, profit = calculate_sale_totals(
        unit_cost_brl=Decimal("10.005"),
        unit_sale_price_brl=Decimal("12.345"),
        quantity=3,
    )

    assert revenue == Decimal("37.04")
    assert total_cost == Decimal("30.02")
    assert profit == Decimal("7.02")


@pytest.mark.parametrize(
    ("unit_cost_brl", "unit_sale_price_brl", "quantity"),
    [
        (Decimal("-0.01"), Decimal("10.00"), 1),
        (Decimal("5.00"), Decimal("0"), 1),
        (Decimal("5.00"), Decimal("-0.01"), 1),
        (Decimal("5.00"), Decimal("10.00"), 0),
        (Decimal("5.00"), Decimal("10.00"), -1),
    ],
)
def test_calculate_sale_totals_rejects_invalid_values(
    unit_cost_brl: Decimal,
    unit_sale_price_brl: Decimal,
    quantity: int,
) -> None:
    with pytest.raises(ValueError):
        calculate_sale_totals(
            unit_cost_brl,
            unit_sale_price_brl,
            quantity,
        )
