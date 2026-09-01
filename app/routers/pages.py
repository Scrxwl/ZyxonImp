from decimal import Decimal
from pathlib import Path
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.crud import list_products, list_sales
from app.services.dates import format_local_datetime

APP_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = APP_DIR / "static"

templates = Jinja2Templates(directory=APP_DIR / "templates")

def format_brl(value: Decimal) -> str:
    formatted = f"{value:,.2f}"
    formatted = formatted.replace(",", "_").replace(".", ",")
    return f"R$ {formatted.replace('_', '.')}"

def static_version(relative_path: str) -> int:
    static_file = STATIC_DIR / relative_path
    return static_file.stat().st_mtime_ns

templates.env.globals["static_version"] = static_version
templates.env.filters["brl"] = format_brl
templates.env.filters["local_datetime"] = format_local_datetime

router = APIRouter(tags=["pages"])

@router.get("/", response_class=HTMLResponse)
def init_page(request: Request):
    products = list_products()
    available_products_count = sum(
        product.quantity > 0 for product in products
    )
    sales = list_sales()
    completed_sales = [
        sale for sale in sales if sale.status == "completed"
    ]
    inventory_value = sum(
        (
            product.unit_cost_brl * product.quantity
            for product in products
        ),
        Decimal("0"),
    )
    total_revenue = sum(
        (sale.total_revenue_brl for sale in completed_sales),
        Decimal("0"),
    )
    total_profit = sum(
        (sale.profit_brl for sale in completed_sales),
        Decimal("0"),
    )
    units_sold = sum(sale.quantity for sale in completed_sales)
    low_stock_products = sorted(
        (product for product in products if product.quantity <= 5),
        key=lambda product: (product.quantity, product.name.casefold()),
    )

    units_sold_by_product: dict[int, int] = {}
    product_names: dict[int, str] = {}

    for sale in completed_sales:
        units_sold_by_product[sale.product_id] = (
            units_sold_by_product.get(sale.product_id, 0) + sale.quantity
        )
        product_names.setdefault(sale.product_id, sale.product_name)

    top_product_name = None
    top_product_units = 0

    if units_sold_by_product:
        top_product_id = max(
            units_sold_by_product,
            key=units_sold_by_product.get,
        )
        top_product_name = product_names[top_product_id]
        top_product_units = units_sold_by_product[top_product_id]

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "title": "Visão geral",
            "active_page": "dashboard",
            "products": products,
            "total_products": len(products),
            "available_products_count": available_products_count,
            "inventory_value": inventory_value,
            "low_stock_count": len(low_stock_products),
            "low_stock_products": low_stock_products[:5],
            "sales": sales,
            "recent_sales": sales[:5],
            "completed_sales_count": len(completed_sales),
            "total_revenue": total_revenue,
            "total_profit": total_profit,
            "units_sold": units_sold,
            "top_product_name": top_product_name,
            "top_product_units": top_product_units,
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
    products = list_products()
    available_products = [
        product for product in products if product.quantity > 0
    ]
    sales = list_sales()
    completed_sales = [
        sale for sale in sales if sale.status == "completed"
    ]
    total_revenue = sum(
        (sale.total_revenue_brl for sale in completed_sales),
        Decimal("0"),
    )
    total_profit = sum(
        (sale.profit_brl for sale in completed_sales),
        Decimal("0"),
    )
    units_sold = sum(sale.quantity for sale in completed_sales)

    return templates.TemplateResponse(
        request=request,
        name="sales.html",
        context={
            "title": "Vendas",
            "active_page": "sales",
            "products": products,
            "available_products": available_products,
            "sales": sales,
            "completed_sales_count": len(completed_sales),
            "total_revenue": total_revenue,
            "total_profit": total_profit,
            "units_sold": units_sold,
        },
    )


@router.get("/calculadora", response_class=HTMLResponse)
def calculator_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="calculator.html",
        context={"title": "Calculadora", "active_page": "calculator"},
    )
