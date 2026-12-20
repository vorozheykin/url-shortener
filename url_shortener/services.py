import re
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Protocol
from urllib.parse import urlsplit

from url_shortener.generator import ALPHABET, CODE_LENGTH, generate_code
from url_shortener.models import Link


def validate_url(url: str) -> None:
    """Validate an HTTP or HTTPS destination URL."""
    if not url or any(character.isspace() for character in url):
        raise ValueError("URL must not be empty or contain whitespace.")

    try:
        parsed = urlsplit(url)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError as error:
        raise ValueError("Invalid URL format.") from error

    if parsed.scheme not in {"http", "https"} or not hostname:
        raise ValueError("URL must contain an HTTP or HTTPS scheme and a host.")

    if port == 0:
        raise ValueError("Invalid port number.")


def validate_alias(alias: str) -> None:
    """Validate a custom alias and protect the generated code format."""
    if not re.fullmatch(r"[a-z0-9_-]{3,32}", alias):
        raise ValueError(
            "Alias must contain 3 to 32 lowercase letters, digits, "
            "hyphens or underscores."
        )

    if len(alias) == CODE_LENGTH and all(
        character in ALPHABET for character in alias
    ):
        raise ValueError("This format is reserved for generated codes.")


class LinkStorage(Protocol):
    """Define the storage operations required by the link service."""

    def add_link(self, link: Link) -> bool: ...


def utc_now() -> datetime:
    """Return the current time in UTC."""
    return datetime.now(UTC)


class LinkService:
    """Manage short link creation and lifecycle."""

    def __init__(
        self,
        storage: LinkStorage,
        clock: Callable[[], datetime] = utc_now,
        generator: Callable[[], str] = generate_code,
    ) -> None:
        self.storage = storage
        self.clock = clock
        self.generator = generator

    def create_link(
        self,
        url: str,
        alias: str | None = None,
        expires_at: datetime | None = None,
    ) -> Link:
        """Create a short link with an optional custom alias."""
        validate_url(url)

        if alias is not None:
            validate_alias(alias)

        now = self.clock()

        for _ in range(10):
            code = alias if alias is not None else self.generator()
            link = Link(code, url, now, expires_at)

            if self.storage.add_link(link):
                return link

            if alias is not None:
                raise ValueError("Alias is already taken.")

        raise RuntimeError("Could not generate a free code.")