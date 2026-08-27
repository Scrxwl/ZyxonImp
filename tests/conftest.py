from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import database
from app.main import app


@pytest.fixture
def isolated_database(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> Generator[Path, None, None]:
    database_path = tmp_path / "data" / "test_zyxonimp.db"
    monkeypatch.setattr(database, "DATABASE_PATH", database_path)
    database.init_db()

    yield database_path


@pytest.fixture
def client(isolated_database: Path) -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client
