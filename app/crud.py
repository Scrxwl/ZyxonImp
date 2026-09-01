import sqlite3
from decimal import Decimal
from app.database import get_connection
from app.exceptions import (
    InsufficientStockError,
    ProductNotFoundError,
    SaleAlreadyCancelledError,
    SaleNotFoundError,
)
from app.schemas import (
    ProductCreate,
    ProductResponse,
    ProductUpdate,
    SaleCancelRequest,
    SaleCreate,
    SaleResponse,
)
from app.services.money import brl_to_cents, cents_to_brl
from app.services.sales import calculate_sale_totals
from app.services.dates import parse_utc_datetime

def create_product(product: ProductCreate) -> int:
    #Converte o valor em reais para um inteiro em centavos
    unit_cost_cents = brl_to_cents(product.unit_cost_brl)

    connection = get_connection()

    try:
        #Os placeholders (?) fazem o sqlite3 inserir os valores pela posição
        cursor = connection.execute(
            """
            INSERT INTO products (
                name,
                quantity,
                unit_cost,
                margin_percent
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                product.name,
                product.quantity,
                unit_cost_cents,
                float(product.margin_percent),
            ),
        )
        connection.commit()
        return int(cursor.lastrowid)
    
    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()

def list_products() -> list[ProductResponse]:
    connection = get_connection()
    try:
        cursor = connection.execute("""
            SELECT id,
                name,
                quantity,
                unit_cost,
                margin_percent,
                created_at,
                updated_at
            FROM products
            ORDER BY name COLLATE NOCASE
          """) #COLLATE NOCASE IGNORA O CASE SENSIVITY

        rows = cursor.fetchall()
        products: list[ProductResponse] = []

        for row in rows:
            product = ProductResponse(
                id=row["id"],
                name=row["name"],
                quantity=row["quantity"],
                unit_cost_brl=cents_to_brl(row["unit_cost"]),
                margin_percent=Decimal(str(row["margin_percent"])),
                created_at=parse_utc_datetime(row["created_at"]),
                updated_at=parse_utc_datetime(row["updated_at"]),
            )
            products.append(product)

        return products
    
    finally:
        connection.close()

def get_product(product_id: int) -> ProductResponse | None:
    connection = get_connection()
    try:
        cursor = connection.execute("""
            SELECT id,
                name,
                quantity,
                unit_cost,
                margin_percent,
                created_at,
                updated_at
            FROM products
            WHERE id = ?
            """, (product_id,))
        
        product_row = cursor.fetchone()

        if product_row is None:
            return None 

        product = ProductResponse(
            id=product_row["id"],
            name=product_row["name"],
            quantity=product_row["quantity"],
            unit_cost_brl=cents_to_brl(product_row["unit_cost"]),
            margin_percent=Decimal(str(product_row["margin_percent"])),
            created_at=parse_utc_datetime(product_row["created_at"]),
            updated_at=parse_utc_datetime(product_row["updated_at"]),
            )
        return product
    
    finally:
        connection.close()

def delete_product(product_id: int) -> bool:
    connection = get_connection()

    try:
        cursor = connection.execute( """ 
            DELETE FROM products
            WHERE id = ? """, (product_id,)
        )
        connection.commit()
        return cursor.rowcount > 0 

    except sqlite3.Error:
        connection.rollback()

        raise

    finally: 
        connection.close()

def update_product(product_id: int, product: ProductUpdate) -> bool:
    cents = brl_to_cents(product.unit_cost_brl)
    connection = get_connection()

    try:
        cursor = connection.execute("""
            UPDATE products
            SET
                name = ?,
                quantity = ?,
                unit_cost = ?,
                margin_percent = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (product.name, product.quantity, cents, float(product.margin_percent), product_id))

        connection.commit()
        return cursor.rowcount > 0 

    except sqlite3.Error:
        connection.rollback()

        raise

    finally: 
        connection.close()

def _sale_row_to_response(row: sqlite3.Row) -> SaleResponse:
    return SaleResponse(
        id=row["id"],
        product_id=row["product_id"],
        product_name=row["product_name"],
        quantity=row["quantity"],
        unit_cost_brl=cents_to_brl(row["unit_cost"]),
        unit_sale_price_brl=cents_to_brl(row["sale_price"]),
        total_revenue_brl=cents_to_brl(row["total_revenue"]),
        profit_brl=cents_to_brl(row["profit"]),
        status=row["status"],
        sold_at=parse_utc_datetime(row["sold_at"]),
        cancelled_at=(
            parse_utc_datetime(row["cancelled_at"])
            if row["cancelled_at"] is not None
            else None
        ),
        cancellation_reason=row["cancellation_reason"],
    )

def create_sale(sale: SaleCreate) -> SaleResponse:
    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT id,
                name,
                quantity,
                unit_cost
            FROM products
            WHERE id = ?
        """, (sale.product_id,)
        )

        product_row = cursor.fetchone()

        if product_row is None:
            raise ProductNotFoundError("Produto não encontrado")
        if sale.quantity > product_row["quantity"]:
            raise InsufficientStockError("Estoque insuficiente")
        
        unit_cost_brl = cents_to_brl(product_row["unit_cost"])

        total_revenue_brl, _total_cost_brl, profit_brl = calculate_sale_totals(
            unit_cost_brl=unit_cost_brl,
            unit_sale_price_brl=sale.unit_sale_price_brl,
            quantity=sale.quantity,
        )

        sale_price_cents = brl_to_cents(sale.unit_sale_price_brl)
        total_revenue_cents = brl_to_cents(total_revenue_brl)
        profit_cents = brl_to_cents(profit_brl)

        stock_cursor = connection.execute("""
            UPDATE products
            SET
                quantity = quantity - ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ? AND quantity >= ?
            """,
        (sale.quantity,sale.product_id,sale.quantity,),
        )

        if stock_cursor.rowcount == 0:
            raise InsufficientStockError("Estoque insuficiente")

        sale_cursor = connection.execute("""
            INSERT INTO sales (
                product_id,
                product_name,
                quantity,
                unit_cost,
                sale_price,
                total_revenue,
                profit
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
            sale.product_id,
            product_row["name"],
            sale.quantity,
            product_row["unit_cost"],
            sale_price_cents,
            total_revenue_cents,
            profit_cents,
            ),
        )

        sale_id = int(sale_cursor.lastrowid)

        sale_result_cursor = connection.execute("""
            SELECT
                id,
                product_id,
                product_name,
                quantity,
                unit_cost,
                sale_price,
                total_revenue,
                profit,
                status,
                sold_at,
                cancelled_at,
                cancellation_reason
            FROM sales
            WHERE id = ?
            """,
            (sale_id,),
        )

        sale_row = sale_result_cursor.fetchone()

        if sale_row is None:
            raise sqlite3.DatabaseError("Venda não foi encontrada")

        sale_response = _sale_row_to_response(sale_row)

        connection.commit()
        return sale_response

    except (sqlite3.Error, ValueError):
        connection.rollback()
        raise

    finally:
        connection.close()

def list_sales() -> list[SaleResponse]:
    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT
                id,
                product_id,
                product_name,
                quantity,
                unit_cost,
                sale_price,
                total_revenue,
                profit,
                status,
                sold_at,
                cancelled_at,
                cancellation_reason
            FROM sales
            ORDER BY sold_at DESC, id DESC
            """
        )

        rows = cursor.fetchall()
        sales: list[SaleResponse] = []

        for row in rows:
            sale = _sale_row_to_response(row)
            sales.append(sale)

        return sales

    finally:
        connection.close()

def cancel_sale(sale_id: int, cancellation: SaleCancelRequest) -> SaleResponse:
    connection = get_connection()

    try:
        cursor = connection.execute("""
            SELECT
                id,
                product_id,
                quantity,
                status
            FROM sales
            WHERE id = ?
            """,
            (sale_id,),
        )
        sale_row = cursor.fetchone()

        if sale_row is None:
            raise SaleNotFoundError("Venda não encontrada")

        if sale_row["status"] == "cancelled":
            raise SaleAlreadyCancelledError("Venda já está cancelada")

        cancel_cursor = connection.execute("""
            UPDATE sales
            SET
                status = 'cancelled',
                cancelled_at = CURRENT_TIMESTAMP,
                cancellation_reason = ?
            WHERE id = ? AND status = 'completed'
            """,
            (
                cancellation.cancellation_reason,
                sale_id,
            ),
        )

        if cancel_cursor.rowcount == 0:
            raise SaleAlreadyCancelledError("Venda já está cancelada")

        stock_cursor = connection.execute(
            """
            UPDATE products
            SET
                quantity = quantity + ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                sale_row["quantity"],
                sale_row["product_id"],
            ),
        )

        if stock_cursor.rowcount == 0:
            raise sqlite3.DatabaseError(
                "Produto relacionado à venda não foi encontrado"
            )

        result_cursor = connection.execute(
            """
            SELECT
                id,
                product_id,
                product_name,
                quantity,
                unit_cost,
                sale_price,
                total_revenue,
                profit,
                status,
                sold_at,
                cancelled_at,
                cancellation_reason
            FROM sales
            WHERE id = ?
            """,
            (sale_id,),
        )
        cancelled_sale_row = result_cursor.fetchone()

        if cancelled_sale_row is None:
            raise sqlite3.DatabaseError("Venda cancelada não foi encontrada")

        response = _sale_row_to_response(cancelled_sale_row)
        connection.commit()
        return response

    except (sqlite3.Error, ValueError):
        connection.rollback()
        raise

    finally:
        connection.close()
