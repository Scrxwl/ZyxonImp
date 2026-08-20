from decimal import Decimal, ROUND_HALF_UP


def brl_to_cents(value: Decimal) -> int:
    new_value = value.quantize(Decimal('0.01'), #formata para 2 casas
    rounding = ROUND_HALF_UP)#arredonda o número para cima
    new_value = int(new_value * 100)

    return new_value