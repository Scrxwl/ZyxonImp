from fastapi import APIRouter, HTTPException, Query
from decimal import Decimal
import httpx
from app.schemas import CurrencyConversionResponse
from app.services.exchange import get_exchange_rate, DEST
from app.services.money import exchange_conversion

router = APIRouter(
    prefix="/exchange",
    tags=["currency"]
)

@router.get("/{currency}", response_model=CurrencyConversionResponse)
async def get_exchange(currency: str, amount: Decimal = Query(gt=0)):
    currency = currency.strip().upper()
    try:
        exchange_rate = await get_exchange_rate(currency)
    except ValueError:
        raise HTTPException(
                status_code=400, detail="Moeda não suportada, tente alguma dessas: USD, EUR ou CNY"
        )
    except httpx.HTTPError:
        raise HTTPException(
                status_code=502, detail="Conversão indisponível no momento"
            )
    conversion = exchange_conversion(amount, exchange_rate)
    response = CurrencyConversionResponse(
        source_currency=currency,
        target_currency= DEST,
        original_amount=amount,
        exchange_rate=exchange_rate,
        converted_amount_brl=conversion
    )
    return response
