import sqlite3
from pathlib import Path

import pytest

from app import database
from app.database import get_connection


def create_product(connection: sqlite3.Connection) -> int:
    cursor = connection.execute(
        """
        INSERT INTO products (name, quantity, unit_cost, margin_percent)
        VALUES (?, ?, ?, ?)
        """,
        ("Fone Bluetooth", 10, 7200, 20),
    )
    assert cursor.lastrowid is not None
    return cursor.lastrowid


def create_sale(
    connection: sqlite3.Connection,
    product_id: int,
    **overrides: object,
) -> int:
    sale: dict[str, object] = {
        "product_id": product_id,
        "product_name": "Fone Bluetooth",
        "quantity": 2,
        "unit_cost": 7200,
        "sale_price": 9000,
        "total_revenue": 18000,
        "profit": 3600,
        "status": "completed",
    }
    sale.update(overrides)
    cursor = connection.execute(
        """
        INSERT INTO sales (
            product_id,
            product_name,
            quantity,
            unit_cost,
            sale_price,
            total_revenue,
            profit,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        tuple(sale.values()),
    )
    assert cursor.lastrowid is not None
    return cursor.lastrowid


def test_init_db_creates_database_and_required_tables(
    isolated_database: Path,
) -> None:
    assert isolated_database.exists()

    connection = get_connection()
    try:
        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = ? AND name IN (?, ?)
            """,
            ("table", "products", "sales"),
        ).fetchall()
    finally:
        connection.close()

    assert {table["name"] for table in tables} == {"products", "sales"}


def test_sales_table_has_expected_columns(isolated_database: Path) -> None:
    connection = get_connection()
    try:
        columns = connection.execute("PRAGMA table_info(sales)").fetchall()
    finally:
        connection.close()

    assert {column["name"] for column in columns} == {
        "id",
        "product_id",
        "product_name",
        "quantity",
        "unit_cost",
        "sale_price",
        "total_revenue",
        "profit",
        "status",
        "sold_at",
        "cancelled_at",
        "cancellation_reason",
    }


def test_sale_receives_active_defaults(isolated_database: Path) -> None:
    connection = get_connection()
    try:
        product_id = create_product(connection)
        cursor = connection.execute(
            """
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
            (product_id, "Fone Bluetooth", 2, 7200, 9000, 18000, 3600),
        )
        sale = connection.execute(
            "SELECT * FROM sales WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()
    finally:
        connection.close()

    assert sale is not None
    assert sale["status"] == "completed"
    assert sale["sold_at"] is not None
    assert sale["cancelled_at"] is None
    assert sale["cancellation_reason"] is None


def test_sales_foreign_key_rejects_missing_product(
    isolated_database: Path,
) -> None:
    connection = get_connection()
    try:
        with pytest.raises(sqlite3.IntegrityError):
            create_sale(connection, product_id=999_999)
    finally:
        connection.close()


@pytest.mark.parametrize(
    ("field", "invalid_value"),
    [
        ("quantity", 0),
        ("unit_cost", -1),
        ("sale_price", 0),
        ("total_revenue", 0),
        ("status", "unknown"),
    ],
)
def test_sales_reject_invalid_values(
    isolated_database: Path,
    field: str,
    invalid_value: object,
) -> None:
    connection = get_connection()
    try:
        product_id = create_product(connection)
        with pytest.raises(sqlite3.IntegrityError):
            create_sale(
                connection,
                product_id,
                **{field: invalid_value},
            )
    finally:
        connection.close()


def test_product_with_sale_cannot_be_deleted(
    isolated_database: Path,
) -> None:
    connection = get_connection()
    try:
        product_id = create_product(connection)
        create_sale(connection, product_id)
        connection.commit()

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                "DELETE FROM products WHERE id = ?",
                (product_id,),
            )
        connection.rollback()

        sale_count = connection.execute(
            "SELECT COUNT(*) FROM sales WHERE product_id = ?",
            (product_id,),
        ).fetchone()[0]
    finally:
        connection.close()

    assert sale_count == 1


def test_init_db_migrates_legacy_sales_table(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    database_path = tmp_path / "legacy" / "zyxonimp.db"
    database_path.parent.mkdir(parents=True)
    monkeypatch.setattr(database, "DATABASE_PATH", database_path)
    connection = sqlite3.connect(database_path)
    try:
        connection.execute(
            """
            CREATE TABLE sales (
                id INTEGER PRIMARY KEY,
                product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_cost INTEGER NOT NULL,
                sale_price INTEGER NOT NULL,
                total_revenue INTEGER NOT NULL,
                profit INTEGER NOT NULL,
                sold_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        connection.execute(
            """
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
            (1, "Produto legado", 1, 5000, 8000, 8000, 3000),
        )
        connection.commit()
    finally:
        connection.close()

    database.init_db()
    migrated_connection = database.get_connection()
    try:
        columns = {
            row["name"]
            for row in migrated_connection.execute(
                "PRAGMA table_info(sales)"
            ).fetchall()
        }
        legacy_sale = migrated_connection.execute(
            "SELECT status, cancelled_at, cancellation_reason FROM sales"
        ).fetchone()
    finally:
        migrated_connection.close()

    assert {"status", "cancelled_at", "cancellation_reason"} <= columns
    assert legacy_sale["status"] == "completed"
    assert legacy_sale["cancelled_at"] is None
    assert legacy_sale["cancellation_reason"] is None


def test_get_connection_enables_foreign_keys(isolated_database: Path) -> None:
    connection = get_connection()
    try:
        foreign_keys_enabled = connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0]
    finally:
        connection.close()

    assert foreign_keys_enabled == 1
