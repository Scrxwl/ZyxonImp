import sqlite3

from app.database import get_connection
from app.schemas import ProductCreate
from app.services.money import brl_to_cents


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
