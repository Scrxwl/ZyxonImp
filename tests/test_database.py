from pathlib import Path

from app.database import get_connection


def test_init_db_creates_database_and_products_table(
    isolated_database: Path,
) -> None:
    assert isolated_database.exists()

    connection = get_connection()
    try:
        table = connection.execute(
            "SELECT name FROM sqlite_master WHERE type = ? AND name = ?",
            ("table", "products"),
        ).fetchone()
    finally:
        connection.close()

    assert table is not None
    assert table["name"] == "products"


def test_get_connection_enables_foreign_keys(isolated_database: Path) -> None:
    connection = get_connection()
    try:
        foreign_keys_enabled = connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0]
    finally:
        connection.close()

    assert foreign_keys_enabled == 1
