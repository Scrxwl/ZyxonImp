from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import init_db
from app.schemas import ProductCreate
from app.crud import create_product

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