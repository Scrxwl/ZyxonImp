from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
from app.database import init_db
from app.schemas import ProductCreate, ProductResponse, ProductUpdate
from app.crud import create_product, list_products, get_product, delete_product, update_product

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

@app.get("/products", response_model=list[ProductResponse]) #modelo de resposta deve ser uma lista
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