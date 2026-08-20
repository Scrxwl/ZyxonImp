from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import init_db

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