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
