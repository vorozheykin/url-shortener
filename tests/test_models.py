from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta, timezone

import pytest

from url_shortener.models import Link, Visit

START = datetime(2026, 12, 20, 11, tzinfo=UTC)
END = START + timedelta(hours=1)
URL = "https://mipt.ru"


@pytest.mark.parametrize("seconds, active", [(-1, True), (0, False), (1, False)])
def test_expiration_boundary(seconds: int, active: bool) -> None:
    link = Link("course", URL, START, END)
    now = END + timedelta(seconds=seconds)

    assert link.is_active(now) is active


def test_disable_without_expiration() -> None:
    link = Link("course", URL, START)

    assert link.is_active(END)

    link.disable()

    assert not link.is_active(END)
    assert not link.is_expired(END)


@pytest.mark.parametrize("end", [START, START - timedelta(seconds=1)])
def test_invalid_expiration(end: datetime) -> None:
    with pytest.raises(ValueError, match="after creation"):
        Link("course", URL, START, end)


@pytest.mark.parametrize("zone", [None, timezone(timedelta(hours=3))])
def test_invalid_timezone(zone: timezone | None) -> None:
    invalid = END.replace(tzinfo=zone)

    with pytest.raises(ValueError, match="UTC"):
        Link("course", URL, invalid)

    with pytest.raises(ValueError, match="UTC"):
        Link("course", URL, START, invalid)

    with pytest.raises(ValueError, match="UTC"):
        Visit("course", invalid)


def test_visit_is_frozen() -> None:
    visit = Visit("course", START)

    with pytest.raises(FrozenInstanceError):
        visit.code = "other"  # type: ignore[misc]  # Test frozen field assignment.
