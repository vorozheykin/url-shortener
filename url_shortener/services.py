import logging
import re
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Protocol
from urllib.parse import urlsplit

from url_shortener.generator import (
    ALPHABET,
    CODE_LENGTH,
    canonical_rotation,
    generate_code,
    is_valid_code,
)
from url_shortener.models import Link, Visit


logger = logging.getLogger(__name__)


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


class AliasTakenError(ValueError):
    """The requested custom alias is already taken."""


class LinkUnavailableError(Exception):
    """The link is disabled or expired."""


def normalize_code(code: str) -> str:
    """Validate a code and return its canonical representation."""
    if len(code) == CODE_LENGTH and all(c in ALPHABET for c in code):
        if not is_valid_code(code):
            raise ValueError("Invalid short code.")

        return canonical_rotation(code)

    validate_alias(code)
    return code


class LinkStorage(Protocol):
    """Define the storage operations required by the link service."""

    def add_link(self, link: Link) -> bool: ...

    def get_link(self, code: str) -> Link | None: ...

    def list_links(self) -> list[Link]: ...

    def disable_link(self, code: str) -> bool: ...

    def record_visit(self, visit: Visit) -> bool: ...

    def visits_by_date(self, code: str) -> dict[str, int]: ...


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
                logger.info("Link created")
                return link

            if alias is not None:
                logger.warning("Creation rejected: alias taken")
                raise AliasTakenError("Alias is already taken.")

        logger.error("Code generation failed: retry limit reached")
        raise RuntimeError("Could not generate a free code.")

    def get_link(self, code: str) -> Link:
        """Retrieve an existing link by code or alias."""
        link = self.storage.get_link(normalize_code(code))

        if link is None:
            raise LookupError("Link not found.")

        return link

    def resolve(self, code: str) -> str:
        """Record a successful visit and return the destination URL."""
        link = self.get_link(code)
        now = self.clock()

        if link.is_disabled:
            logger.warning("Redirect rejected: disabled link")
            raise LinkUnavailableError("Link is disabled.")

        if link.is_expired(now):
            logger.warning("Redirect rejected: expired link")
            raise LinkUnavailableError("Link has expired.")

        if not self.storage.record_visit(Visit(link.code, now)):
            raise LinkUnavailableError("Link is no longer active.")

        logger.info("Visit recorded")
        return link.original_url

    def disable_link(self, code: str) -> None:
        """Disable a link by code or alias."""
        if not self.storage.disable_link(normalize_code(code)):
            raise LookupError("Link not found.")

        logger.info("Link disabled")

    def get_stats(self, code: str) -> dict[str, int]:
        """Return daily visit statistics for an existing link."""
        link = self.get_link(code)
        return self.storage.visits_by_date(link.code)

    def list_links(self) -> list[Link]:
        """Return all stored links."""
        return self.storage.list_links()