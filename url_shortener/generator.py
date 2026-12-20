import secrets
from collections.abc import Callable, Iterator

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyz"
CODE_LENGTH = 7
ALPHABET_SIZE = len(ALPHABET)
MAX_GENERATION_ATTEMPTS = 10


def calculate_check_digit(word: str) -> str:
    """Calculate the check digit using modular arithmetic."""

    if len(word) != CODE_LENGTH - 1:
        raise ValueError(f"Word must contain exactly {CODE_LENGTH - 1} characters.")

    total = 0

    for character in word:
        if character not in ALPHABET:
            raise ValueError(f"Invalid character: {character!r}")

        total += ALPHABET.index(character)

    check_index = (-total) % ALPHABET_SIZE

    return ALPHABET[check_index]


def cyclic_rotations(word: str) -> Iterator[str]:
    """Generate all cyclic rotations of a word."""

    for i in range(len(word)):
        yield word[i:] + word[:i]


def canonical_rotation(word: str) -> str:
    """Return the lexicographically smallest cyclic rotation of a word."""

    if not word:
        raise ValueError("Word must not be empty.")

    return min(cyclic_rotations(word))


def generate_code(
    choose: Callable[[str], str] = secrets.choice,
) -> str:
    """Generate a canonical seven-character code with a valid checksum."""

    for _ in range(MAX_GENERATION_ATTEMPTS):
        word = "".join(choose(ALPHABET) for _ in range(CODE_LENGTH - 1))
        code = word + calculate_check_digit(word)

        if code != "0" * CODE_LENGTH:
            return canonical_rotation(code)

    raise RuntimeError("Could not generate a valid code.")


def is_valid_code(code: str) -> bool:
    """Check whether a generated code satisfies the mathematical constraints."""

    if len(code) != CODE_LENGTH:
        return False

    if code == "0" * CODE_LENGTH:
        return False

    if any(character not in ALPHABET for character in code):
        return False

    return calculate_check_digit(code[:-1]) == code[-1]
