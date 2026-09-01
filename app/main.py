from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.database import init_db

from app.routers.exchange import router as exchange_router
from app.routers.pages import router as pages_router
from app.routers.products import router as products_router
from app.routers.system import router as system_router
from app.routers.pricing import router as pricing_router
from app.routers.imports import router as imports_router
from app.routers.sales import router as sales_router

APP_DIR = Path(__file__).resolve().parent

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

app.mount("/static",
          StaticFiles(directory=APP_DIR / "static"),
          name="static")

app.include_router(system_router)
app.include_router(pages_router)
app.include_router(products_router)
app.include_router(exchange_router)
app.include_router(pricing_router)
app.include_router(imports_router)
app.include_router(sales_router)
