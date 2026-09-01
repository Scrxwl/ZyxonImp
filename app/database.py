import sqlite3
from pathlib import Path

#pasta raiz do projeto - __file -> sai do arquivo atual -> parent volta para um diretório acima
PROJECT_ROOT = Path(__file__).resolve().parent.parent

#caminho que o banco vai ser criado
DATABASE_PATH = PROJECT_ROOT /"data"/"zyxonimp.db"

#inicia a conexao do banco
def get_connection() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True) #cria a pasta data se não tiver
    connection = sqlite3.connect(DATABASE_PATH) #cria arquivo e/ou conecta no arquivo zyxonimp.db
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON") #comando do sqlite que fiscaliza relacionamentos

    return connection

def init_db() -> None:
    connection = get_connection() 

    try:
        connection.execute( """
            CREATE TABLE IF NOT EXISTS products( 
            id                  INTEGER PRIMARY KEY,
            name                TEXT NOT NULL,
            quantity            INTEGER NOT NULL DEFAULT 0 CHECK(quantity >= 0),
            unit_cost           INTEGER NOT NULL CHECK(unit_cost >= 0),
            margin_percent      REAL NOT NULL DEFAULT 30 CHECK(0 <= margin_percent AND margin_percent < 100),
            created_at          TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at          TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS sales(
            id                      INTEGER PRIMARY KEY,
            product_id              INTEGER NOT NULL REFERENCES products(id),
            product_name            TEXT NOT NULL,
            quantity                INTEGER NOT NULL CHECK(quantity > 0),
            unit_cost               INTEGER NOT NULL CHECK(unit_cost >= 0),
            sale_price              INTEGER NOT NULL CHECK(sale_price > 0),
            total_revenue           INTEGER NOT NULL CHECK(total_revenue > 0),
            profit                  INTEGER NOT NULL,
            status                  TEXT NOT NULL DEFAULT 'completed' CHECK(status IN ('completed', 'cancelled')),
            sold_at                 TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            cancelled_at            TEXT,
            cancellation_reason     TEXT
            )
            """)

        sales_columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(sales)").fetchall()
        }

        if "status" not in sales_columns:
            connection.execute(
                """
                ALTER TABLE sales
                ADD COLUMN status TEXT NOT NULL DEFAULT 'completed'
                CHECK(status IN ('completed', 'cancelled'))
                """
            )

        if "cancelled_at" not in sales_columns:
            connection.execute(
                "ALTER TABLE sales ADD COLUMN cancelled_at TEXT"
            )

        if "cancellation_reason" not in sales_columns:
            connection.execute(
                "ALTER TABLE sales ADD COLUMN cancellation_reason TEXT"
            )

        connection.commit()
    finally: 
        connection.close()
