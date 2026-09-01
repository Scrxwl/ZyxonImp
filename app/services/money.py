from decimal import Decimal, ROUND_HALF_UP


def brl_to_cents(value: Decimal) -> int:
    new_value = value.quantize(Decimal('0.01'), #formata para 2 casas
    rounding = ROUND_HALF_UP)#arredonda o número para cima
    new_value = int(new_value * 100)

    return new_value

def cents_to_brl(cost: int) -> Decimal:
    cost = cost / Decimal("100")
    new_cost = cost.quantize(Decimal('0.01'))

    return new_cost

def exchange_conversion(original_amount, exchange_rate) -> Decimal:
    calc = original_amount * exchange_rate
    calc = calc.quantize(Decimal('0.01'), rounding = ROUND_HALF_UP)

    return calc

def suggest_sale_price(cost: Decimal, margin_percent: Decimal) -> Decimal:
    if cost < 0:
        raise ValueError("O custo não pode ser negativo")
    if margin_percent < 0:
        raise ValueError("A margem tem que ser positiva")
    if margin_percent >= Decimal("100"):
        raise ValueError("A margem tem que ser menor que 100")

    margin_decimal = margin_percent/Decimal("100")

    suggested_sale_price = cost/(Decimal("1")-margin_decimal)
    suggested_sale_price = suggested_sale_price.quantize(Decimal('0.01'), rounding = ROUND_HALF_UP)

    return suggested_sale_price
