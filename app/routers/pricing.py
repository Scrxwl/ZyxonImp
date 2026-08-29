from fastapi import APIRouter

from app.schemas import PriceSuggestionRequest, PriceSuggestionResponse
from app.services.money import suggest_sale_price


router = APIRouter(prefix="/pricing", tags=["pricing"])


@router.post("/suggest", response_model=PriceSuggestionResponse)
def suggestion_price(real_cost: PriceSuggestionRequest):
    suggested_price = suggest_sale_price(real_cost.cost_brl, real_cost.margin_percent)
    expected_profit = suggested_price - real_cost.cost_brl

    response = PriceSuggestionResponse(
        cost_brl=real_cost.cost_brl,
        margin_percent=real_cost.margin_percent,
        suggested_sale_price_brl=suggested_price,
        expected_profit_brl=expected_profit,
    )

    return response
