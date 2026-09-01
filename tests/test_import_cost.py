from decimal import Decimal

import pytest

from app.services.import_cost import calc_total_import_cost, calc_unit_cost


@pytest.mark.parametrize(
    (
        "product_cost_brl",
        "freight_brl",
        "taxes_brl",
        "other_costs_brl",
        "expected",
    ),
    [
        (
            Decimal("520.00"),
            Decimal("104.00"),
            Decimal("80.00"),
            Decimal("20.00"),
            Decimal("724.00"),
        ),
        (
            Decimal("100.00"),
            Decimal("0"),
            Decimal("0"),
            Decimal("0"),
            Decimal("100.00"),
        ),
        (
            Decimal("10.005"),
            Decimal("0"),
            Decimal("0"),
            Decimal("0"),
            Decimal("10.01"),
        ),
        (
            Decimal("0"),
            Decimal("0"),
            Decimal("0"),
            Decimal("0"),
            Decimal("0.00"),
        ),
    ],
)
def test_calc_total_import_cost(
    product_cost_brl: Decimal,
    freight_brl: Decimal,
    taxes_brl: Decimal,
    other_costs_brl: Decimal,
    expected: Decimal,
) -> None:
    result = calc_total_import_cost(
        product_cost_brl,
        freight_brl,
        taxes_brl,
        other_costs_brl,
    )

    assert result == expected


@pytest.mark.parametrize(
    ("product_cost_brl", "freight_brl", "taxes_brl", "other_costs_brl"),
    [
        (Decimal("-0.01"), Decimal("0"), Decimal("0"), Decimal("0")),
        (Decimal("0"), Decimal("-0.01"), Decimal("0"), Decimal("0")),
        (Decimal("0"), Decimal("0"), Decimal("-0.01"), Decimal("0")),
        (Decimal("0"), Decimal("0"), Decimal("0"), Decimal("-0.01")),
    ],
)
def test_calc_total_import_cost_rejects_negative_values(
    product_cost_brl: Decimal,
    freight_brl: Decimal,
    taxes_brl: Decimal,
    other_costs_brl: Decimal,
) -> None:
    with pytest.raises(ValueError):
        calc_total_import_cost(
            product_cost_brl,
            freight_brl,
            taxes_brl,
            other_costs_brl,
        )


@pytest.mark.parametrize(
    ("total_cost_brl", "quantity", "expected"),
    [
        (Decimal("724.00"), 10, Decimal("72.40")),
        (Decimal("100.00"), 3, Decimal("33.33")),
        (Decimal("1.00"), 8, Decimal("0.13")),
        (Decimal("0"), 10, Decimal("0.00")),
    ],
)
def test_calc_unit_cost(
    total_cost_brl: Decimal,
    quantity: int,
    expected: Decimal,
) -> None:
    assert calc_unit_cost(total_cost_brl, quantity) == expected


@pytest.mark.parametrize(
    ("total_cost_brl", "quantity"),
    [
        (Decimal("-0.01"), 1),
        (Decimal("100.00"), 0),
        (Decimal("100.00"), -1),
    ],
)
def test_calc_unit_cost_rejects_invalid_values(
    total_cost_brl: Decimal,
    quantity: int,
) -> None:
    with pytest.raises(ValueError):
        calc_unit_cost(total_cost_brl, quantity)
