from fastapi import APIRouter, HTTPException
import httpx
from decimal import Decimal
from app.schemas import ImportCalculationRequest, ImportCalculationResponse
from app.services.exchange import get_exchange_rate
from app.services.money import exchange_conversion, suggest_sale_price
from app.services.import_cost import calc_unit_cost, calc_total_import_cost

router = APIRouter(prefix = "/imports", tags = ["imports"])

@router.post("/calculate", response_model = ImportCalculationResponse)   
async def get_all_costs(data: ImportCalculationRequest) -> ImportCalculationResponse:
    try:
        product_exchange_rate = await get_exchange_rate(data.product_currency)
    except httpx.HTTPError:
        raise HTTPException(
            status_code=502, detail="Não foi possível consultar a cotação"
        )
    product_cost_brl = exchange_conversion(data.product_amount, product_exchange_rate)

    freight_exchange_rate: Decimal | None = None

    if data.freight_amount == 0:
        freight_cost_brl = Decimal("0.00")
    elif data.freight_currency == "BRL":
        freight_cost_brl = data.freight_amount
    elif data.freight_currency == data.product_currency:
        freight_exchange_rate = product_exchange_rate
        freight_cost_brl = exchange_conversion(data.freight_amount, freight_exchange_rate)
    else:
        try:
            freight_exchange_rate = await get_exchange_rate(data.freight_currency)
        except httpx.HTTPError:
            raise HTTPException(
                status_code=502, detail="Não foi possível consultar a cotação"
            )
    
        freight_cost_brl = exchange_conversion(data.freight_amount, freight_exchange_rate) 

    total_import_cost_brl = calc_total_import_cost(product_cost_brl, freight_cost_brl, data.taxes_brl, data.other_costs_brl)

    unit_cost_brl = calc_unit_cost(total_import_cost_brl, data.quantity)

    suggested_sale_price_brl = suggest_sale_price(unit_cost_brl, data.margin_percent)

    expected_profit_per_unit_brl = suggested_sale_price_brl - unit_cost_brl

    projected_profit_brl = expected_profit_per_unit_brl * Decimal(data.quantity)

    response = ImportCalculationResponse(
        product_currency = data.product_currency,
        product_amount = data.product_amount,
        product_exchange_rate = product_exchange_rate,
        product_cost_brl = product_cost_brl,
        freight_currency = data.freight_currency,
        freight_amount = data.freight_amount,
        freight_exchange_rate = freight_exchange_rate,
        freight_cost_brl = freight_cost_brl,
        taxes_brl = data.taxes_brl, 
        other_costs_brl = data.other_costs_brl,
        total_import_cost_brl = total_import_cost_brl,
        quantity = data.quantity,
        unit_cost_brl = unit_cost_brl,
        margin_percent = data.margin_percent,
        suggested_sale_price_brl = suggested_sale_price_brl,
        expected_profit_per_unit_brl = expected_profit_per_unit_brl,
        projected_profit_brl = projected_profit_brl
    )

    return response
