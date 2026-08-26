from decimal import Decimal
import httpx

CURRENCY_SUP = ["CNY", "USD", "EUR"]
DEST = "BRL"
BASE = "https://economia.awesomeapi.com.br/json/last"

async def get_exchange_rate(currency: str) -> Decimal:
    currency = currency.strip().upper()

    if currency in CURRENCY_SUP:
        pair = currency + "-" + DEST
        json_key = currency + DEST
    else:    
        raise ValueError

    final = BASE + "/" + pair

    async with httpx.AsyncClient() as client:
        response = await client.get(final, timeout=10.0)
        response.raise_for_status()
        result = response.json()
        exchange_rate = Decimal(result[json_key]["ask"])
        return exchange_rate

