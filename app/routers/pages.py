from pathlib import Path
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.crud import list_products


APP_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = APP_DIR / "static"

templates = Jinja2Templates(directory=APP_DIR / "templates")


def static_version(relative_path: str) -> int:
    static_file = STATIC_DIR / relative_path
    return static_file.stat().st_mtime_ns


templates.env.globals["static_version"] = static_version

router = APIRouter(tags=["pages"])

@router.get("/", response_class=HTMLResponse)
def init_page(request: Request):
    products = list_products()
    total_units = sum(product.quantity for product in products)
    inventory_value = sum(
        product.unit_cost_brl * product.quantity for product in products
    )

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "title": "Visão geral",
            "active_page": "dashboard",
            "products": products,
            "total_products": len(products),
            "total_units": total_units,
            "inventory_value": f"{inventory_value:.2f}",
        },
    )


@router.get("/estoque", response_class=HTMLResponse)
def stock_page(request: Request):
    products = list_products()

    return templates.TemplateResponse(
        request=request,
        name="stock.html",
        context={
            "title": "Estoque",
            "active_page": "stock",
            "products": products,
            "total_products": len(products),
        },
    )


@router.get("/vendas", response_class=HTMLResponse)
def sales_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="sales.html",
        context={"title": "Vendas", "active_page": "sales"},
    )


@router.get("/calculadora", response_class=HTMLResponse)
def calculator_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="calculator.html",
        context={"title": "Calculadora", "active_page": "calculator"},
    )
