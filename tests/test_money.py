from decimal import Decimal

import pytest

from app.services.money import (
    brl_to_cents,
    cents_to_brl,
    exchange_conversion,
    suggest_sale_price,
)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (Decimal("0"), 0),
        (Decimal("19.90"), 1990),
        (Decimal("19.995"), 2000),
        (Decimal("10.004"), 1000),
    ],
)
def test_brl_to_cents(value: Decimal, expected: int) -> None:
    assert brl_to_cents(value) == expected


@pytest.mark.parametrize(
    ("cents", "expected"),
    [
        (0, Decimal("0.00")),
        (1, Decimal("0.01")),
        (1990, Decimal("19.90")),
    ],
)
def test_cents_to_brl(cents: int, expected: Decimal) -> None:
    assert cents_to_brl(cents) == expected


@pytest.mark.parametrize(
    ("amount", "rate", "expected"),
    [
        (Decimal("100"), Decimal("5.1591"), Decimal("515.91")),
        (Decimal("1"), Decimal("0.76752938"), Decimal("0.77")),
        (Decimal("2.50"), Decimal("6.0205"), Decimal("15.05")),
    ],
)
def test_exchange_conversion(
    amount: Decimal, rate: Decimal, expected: Decimal
) -> None:
    assert exchange_conversion(amount, rate) == expected


@pytest.mark.parametrize(
    ("cost", "margin_percent", "expected"),
    [
        (Decimal("100.00"), Decimal("20"), Decimal("125.00")),
        (Decimal("200.00"), Decimal("0"), Decimal("200.00")),
        (Decimal("75.50"), Decimal("30"), Decimal("107.86")),
        (Decimal("19.99"), Decimal("35"), Decimal("30.75")),
    ],
)
def test_suggest_sale_price(
    cost: Decimal,
    margin_percent: Decimal,
    expected: Decimal,
) -> None:
    assert suggest_sale_price(cost, margin_percent) == expected


@pytest.mark.parametrize(
    ("cost", "margin_percent"),
    [
        (Decimal("-0.01"), Decimal("20")),
        (Decimal("100.00"), Decimal("-0.01")),
        (Decimal("100.00"), Decimal("100")),
        (Decimal("100.00"), Decimal("120")),
    ],
)
def test_suggest_sale_price_rejects_invalid_values(
    cost: Decimal,
    margin_percent: Decimal,
) -> None:
    with pytest.raises(ValueError):
        suggest_sale_price(cost, margin_percent)
