from decimal import Decimal, ROUND_HALF_UP

def calc_total_import_cost(product_cost_brl: Decimal, freight_brl: Decimal,
                           taxes_brl: Decimal, other_costs_brl: Decimal) -> Decimal:
    if product_cost_brl < 0:
        raise ValueError("O custo não pode ser negativo")
    if freight_brl < 0:
        raise ValueError("O frete não pode ser negativo")
    if taxes_brl < 0:
        raise ValueError("A taxa não pode ser negativa")
    if other_costs_brl < 0:
        raise ValueError("Os custos não podem ser negativos")

    all_costs = product_cost_brl + freight_brl + taxes_brl + other_costs_brl
    all_costs =  all_costs.quantize(Decimal('0.01'), rounding = ROUND_HALF_UP)

    return all_costs

def calc_unit_cost(total_cost_brl: Decimal, quantity: int) -> Decimal:
    if total_cost_brl < 0:
        raise ValueError("O custo total não pode ser negativo")
    if quantity <= 0:
        raise ValueError("Adicione um valor válido(maior que 0)")

    unit_cost = total_cost_brl / Decimal(quantity)
    new_unit_cost = unit_cost.quantize(Decimal('0.01'), rounding = ROUND_HALF_UP)

    return new_unit_cost
