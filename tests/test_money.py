from decimal import Decimal

import pytest

from app.services.money import brl_to_cents, cents_to_brl, exchange_conversion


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
