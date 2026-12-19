from collections.abc import Iterator

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyz"
CODE_LENGTH = 7
ALPHABET_SIZE = len(ALPHABET)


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