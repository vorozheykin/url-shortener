from dataclasses import dataclass
from datetime import datetime, timedelta


def _require_utc(value: datetime) -> None:
    if value.utcoffset() != timedelta(0):
        raise ValueError("Expected a datetime in UTC.")


@dataclass
class Link:
    """Represent a short link and its lifecycle."""

    code: str
    original_url: str
    created_at: datetime
    expires_at: datetime | None = None
    is_disabled: bool = False

    def __post_init__(self) -> None:
        _require_utc(self.created_at)

        if self.expires_at is not None:
            _require_utc(self.expires_at)

            if self.expires_at <= self.created_at:
                raise ValueError("Expiration must be after creation.")

    def is_expired(self, now: datetime) -> bool:
        """Return whether the link has expired."""
        return self.expires_at is not None and now >= self.expires_at

    def is_active(self, now: datetime) -> bool:
        """Return whether the link is available for redirection."""
        return not self.is_disabled and not self.is_expired(now)

    def disable(self) -> None:
        """Disable the link permanently."""
        self.is_disabled = True


@dataclass(frozen=True)
class Visit:
    """Represent a successful visit to a short link."""

    code: str
    visited_at: datetime

    def __post_init__(self) -> None:
        _require_utc(self.visited_at)
