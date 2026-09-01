import sqlite3
from app.services.sales import calculate_sale_totals
from app.database import get_connection
from app.schemas import ProductCreate, ProductResponse, ProductUpdate, SaleCreate, SaleResponse
from app.services.money import brl_to_cents, cents_to_brl
from decimal import Decimal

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
            updated_at FROM products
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
                created_at=row["created_at"],
                updated_at=row["updated_at"],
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
                    updated_at FROM products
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
                        created_at=product_row["created_at"],
                        updated_at=product_row["updated_at"],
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
        """, (sale.product_id,))

        product_row = cursor.fetchone()

        if product_row is None:
            raise ValueError("Produto não encontrado")
        if sale.quantity > product_row["quantity"]:
            raise ValueError("Estoque insuficiente")
        
        unit_cost_brl = cents_to_brl(product_row["unit_cost"])

        total_revenue_brl, total_cost_brl, profit_brl = calculate_sale_totals(
            unit_cost_brl=unit_cost_brl,
            unit_sale_price_brl=sale.unit_sale_price_brl,
            quantity=sale.quantity,
        )
        
    except (sqlite3.Error, ValueError):
        connection.rollback()
        raise

    finally:
        connection.close()