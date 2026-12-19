import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from url_shortener.database import SQLiteStorage
from url_shortener.models import Link


@pytest.fixture
def storage(tmp_path: Path) -> SQLiteStorage:
    database = SQLiteStorage(tmp_path / "test.db")
    database.initialize()
    return database


@pytest.fixture
def sample_link() -> Link:
    created_at = datetime(2026, 12, 20, 12, tzinfo=UTC)

    return Link(
        code="abracas",
        original_url="https://mipt.ru",
        created_at=created_at,
        expires_at=created_at + timedelta(days=7),
    )


def test_add_and_get_link(storage: SQLiteStorage, sample_link: Link) -> None:
    storage.add_link(sample_link)

    assert storage.get_link(sample_link.code) == sample_link


def test_unknown_link(storage: SQLiteStorage) -> None:
    assert storage.get_link("unknown") is None


def test_duplicate_code(storage: SQLiteStorage, sample_link: Link) -> None:
    storage.add_link(sample_link)

    with pytest.raises(sqlite3.IntegrityError):
        storage.add_link(sample_link)


def test_persistence(storage: SQLiteStorage, sample_link: Link) -> None:
    storage.add_link(sample_link)

    reopened = SQLiteStorage(storage.path)
    reopened.initialize()

    assert reopened.get_link(sample_link.code) == sample_link