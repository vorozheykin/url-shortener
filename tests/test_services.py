import pytest

from url_shortener.services import validate_alias, validate_url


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