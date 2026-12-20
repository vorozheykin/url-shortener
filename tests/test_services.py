from datetime import UTC, datetime
from pathlib import Path

import pytest

from url_shortener.database import SQLiteStorage
from url_shortener.services import (
    LinkService,
    LinkUnavailableError,
    validate_alias,
    validate_url,
)


@pytest.mark.parametrize(
    "url",
    [
        "https://mipt.ru",
        "http://example.com",
        "https://example.com/course?id=42",
        "http://localhost:8000",
    ],
)
def test_valid_url(url: str) -> None:
    validate_url(url)


@pytest.mark.parametrize(
    "url",
    [
        "",
        "example.com",
        "ftp://example.com",
        "https://",
        "https://example com",
        "https://example.com:99999",
    ],
)
def test_invalid_url(url: str) -> None:
    with pytest.raises(ValueError):
        validate_url(url)


@pytest.mark.parametrize(
    "alias",
    [
        "course",
        "python",
        "my-link",
        "mipt2026",
        "my_course",
    ],
)
def test_valid_alias(alias: str) -> None:
    validate_alias(alias)


@pytest.mark.parametrize(
    "alias",
    [
        "",
        "ab",
        "ABC",
        "my link",
        "course!",
        "a" * 33,
        "abracas",
        "bracasa",
        "abracat",
    ],
)
def test_invalid_alias(alias: str) -> None:
    with pytest.raises(ValueError):
        validate_alias(alias)


@pytest.fixture
def storage(tmp_path: Path) -> SQLiteStorage:
    database = SQLiteStorage(tmp_path / "links.db")
    database.initialize()
    return database


def test_custom_alias(storage: SQLiteStorage) -> None:
    now = datetime(2026, 12, 20, tzinfo=UTC)
    service = LinkService(storage, clock=lambda: now)

    link = service.create_link("https://mipt.ru", alias="course")

    assert link.created_at == now

    with pytest.raises(ValueError, match="already taken"):
        service.create_link("https://example.com", alias="course")

    assert storage.get_link("course") == link


def test_code_collision(storage: SQLiteStorage) -> None:
    codes = iter(["abracas", "abracas", "1c6cd8k"])
    service = LinkService(storage, generator=lambda: next(codes))

    first = service.create_link("https://mipt.ru")
    second = service.create_link("https://example.com")

    assert first.code == "abracas"
    assert second.code == "1c6cd8k"
    assert storage.get_link(first.code) == first


def test_retry_limit(storage: SQLiteStorage) -> None:
    service = LinkService(storage, generator=lambda: "abracas")

    service.create_link("https://mipt.ru")

    with pytest.raises(RuntimeError, match="free code"):
        service.create_link("https://example.com")


def test_rotated_visits(storage: SQLiteStorage) -> None:
    now = datetime(2026, 12, 20, tzinfo=UTC)
    service = LinkService(
        storage,
        clock=lambda: now,
        generator=lambda: "abracas",
    )

    link = service.create_link("https://mipt.ru")

    assert service.get_link("bracasa") == link
    assert service.get_stats("abracas") == {}

    assert service.resolve("casabra") == link.original_url
    assert service.resolve("abracas") == link.original_url

    service.disable_link("bracasa")

    with pytest.raises(LinkUnavailableError, match="disabled"):
        service.resolve("abracas")

    assert service.get_stats("casabra") == {"2026-12-20": 2}


def test_alias_expiration(storage: SQLiteStorage) -> None:
    now = datetime(2026, 12, 20, 11, tzinfo=UTC)
    end = now.replace(hour=12)
    service = LinkService(storage, clock=lambda: now)

    link = service.create_link(
        "https://mipt.ru",
        alias="my-link",
        expires_at=end,
    )

    assert service.resolve("my-link") == link.original_url

    now = end

    with pytest.raises(LinkUnavailableError, match="expired"):
        service.resolve("my-link")

    assert service.get_stats("my-link") == {"2026-12-20": 1}


def test_invalid_and_missing_codes(storage: SQLiteStorage) -> None:
    service = LinkService(storage)

    with pytest.raises(ValueError, match="Invalid short code"):
        service.resolve("abracat")

    with pytest.raises(LookupError):
        service.resolve("missing-link")

    with pytest.raises(LookupError):
        service.disable_link("missing-link")


def test_logging(
    storage: SQLiteStorage,
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level("INFO", logger="url_shortener.services")

    service = LinkService(storage)

    service.create_link(
        "https://example.com/?token=private",
        alias="course",
    )

    with pytest.raises(ValueError):
        service.create_link("https://example.com", alias="course")

    assert "Link created" in caplog.messages
    assert "Creation rejected: alias taken" in caplog.messages
    assert "private" not in caplog.text
