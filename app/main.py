from fastapi import FastAPI, HTTPException, Query
from contextlib import asynccontextmanager
from app.database import init_db
from app.schemas import ProductCreate, ProductResponse, ProductUpdate, CurrencyConversionResponse
from app.crud import create_product, list_products, get_product, delete_product, update_product
from app.services.exchange import get_exchange_rate, DEST
from app.services.money import exchange_conversion
from decimal import Decimal
import httpx

#define a vida útil
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title="ZyxonImp",
    description="Hub para gestão de importações, estoque e vendas",
    version="0.1.0",
    lifespan=lifespan,
    )



@app.get("/")
def pagina_inicial():
    return {
        "aplicacao": "ZyxonImp",
        "status": "funcionando",
    }

@app.get("/status")
def verificar_saude():
    return {"status": "ok"}

@app.post("/products", status_code=201)
def add_product(product: ProductCreate):
    product_id = create_product(product)
    return {"id": product_id, 
           "message": "Produto adicionado"}

@app.get("/products", response_model=list[ProductResponse])
def get_products():
    return list_products()

@app.get("/products/{product_id}", response_model=ProductResponse)
def read_product(product_id: int):
    product = get_product(product_id)

    if product is None:
        raise HTTPException(
            status_code=404, detail="Produto não encontrado"
        )

    return product

@app.delete("/products/{product_id}")
def remove_product(product_id: int):
    deleted = delete_product(product_id)
    if not deleted: 
        raise HTTPException(
            status_code=404, detail="Produto não encontrado"
        )

    return{"id": product_id,
           "message": "Produto removido"}

@app.put("/products/{product_id}", response_model=ProductResponse)
def edit_product(product_id: int, product: ProductUpdate):
    updated = update_product(product_id, product)
    if not updated:
         raise HTTPException(
                    status_code=404, detail="Produto não encontrado"
                )

    return get_product(product_id)

@app.get("/exchange/{currency}", response_model=CurrencyConversionResponse)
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