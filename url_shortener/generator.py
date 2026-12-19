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