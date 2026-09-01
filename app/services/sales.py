from decimal import Decimal, ROUND_HALF_UP


def calculate_sale_totals(
    unit_cost_brl: Decimal,
    unit_sale_price_brl: Decimal,
    quantity: int,
) -> tuple[Decimal, Decimal, Decimal]:
    if unit_cost_brl < 0:
        raise ValueError("O custo não pode ser negativo")
    if unit_sale_price_brl <= 0:
        raise ValueError("O valor da venda tem que ser maior que 0")
    if quantity <= 0:
        raise ValueError("Insira uma quantidade válida")

    decimal_quantity = Decimal(quantity)

    revenue = unit_sale_price_brl * decimal_quantity
    revenue = revenue.quantize(Decimal('0.01'), rounding = ROUND_HALF_UP)

    total_cost = unit_cost_brl * decimal_quantity
    total_cost = total_cost.quantize(Decimal('0.01'), rounding = ROUND_HALF_UP)

    profit = revenue - total_cost
    profit = profit.quantize(Decimal('0.01'), rounding = ROUND_HALF_UP)

    return revenue, total_cost, profit
