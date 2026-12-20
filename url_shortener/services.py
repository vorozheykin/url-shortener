import re
from urllib.parse import urlsplit

from url_shortener.generator import ALPHABET, CODE_LENGTH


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