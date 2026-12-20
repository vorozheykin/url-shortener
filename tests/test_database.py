import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from url_shortener.database import SQLiteStorage
from url_shortener.models import Link, Visit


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


def test_disable_link(storage: SQLiteStorage, sample_link: Link) -> None:
    storage.add_link(sample_link)

    assert storage.disable_link(sample_link.code)

    saved = storage.get_link(sample_link.code)

    assert saved is not None and saved.is_disabled
    assert not storage.record_visit(Visit(sample_link.code, sample_link.created_at))
    assert storage.visits_by_date(sample_link.code) == {}


def test_visit_at_expiration(storage: SQLiteStorage, sample_link: Link) -> None:
    storage.add_link(sample_link)

    assert sample_link.expires_at is not None
    assert not storage.record_visit(Visit(sample_link.code, sample_link.expires_at))


def test_visits_by_date(storage: SQLiteStorage, sample_link: Link) -> None:
    storage.add_link(sample_link)

    code = sample_link.code
    midnight = sample_link.created_at + timedelta(hours=12)

    for seconds in (-2, -1, 0):
        assert storage.record_visit(
            Visit(code, midnight + timedelta(seconds=seconds))
        )

    assert storage.visits_by_date(code) == {
        "2026-12-20": 2,
        "2026-12-21": 1,
    }


def test_unknown_code(storage: SQLiteStorage, sample_link: Link) -> None:
    assert not storage.disable_link("unknown")
    assert not storage.record_visit(Visit("unknown", sample_link.created_at))