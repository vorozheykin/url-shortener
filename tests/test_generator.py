import pytest

from url_shortener.generator import (
    ALPHABET,
    calculate_check_digit,
    canonical_rotation,
    cyclic_rotations,
    generate_code,
    is_valid_code,
)


@pytest.mark.parametrize(
    "word, expected",
    [
        ("abraca", "s"),
        ("000000", "0"),
        ("111111", "u"),
        ("python", "s"),
        ("abcdef", "x"),
    ],
)
def test_calculate_check_digit(word: str, expected: str) -> None:
    assert calculate_check_digit(word) == expected


@pytest.mark.parametrize("word", ["abc", "abcdefg", "abcde!", "ABCDEa", "abcde "])
def test_invalid_input_raises_value_error(word: str) -> None:
    with pytest.raises(ValueError):
        calculate_check_digit(word)


def test_cyclic_rotations() -> None:
    assert list(cyclic_rotations("abc")) == ["abc", "bca", "cab"]
    assert list(cyclic_rotations("abab")) == ["abab", "baba", "abab", "baba"]


def test_empty_word_has_no_canonical_rotation() -> None:
    with pytest.raises(ValueError, match="Word must not be empty"):
        canonical_rotation("")


def test_rotations_share_one_canonical_code() -> None:
    for rotation in cyclic_rotations("abracas"):
        assert canonical_rotation(rotation) == "abracas"
        assert is_valid_code(rotation)


def test_canonical_rotation_is_idempotent() -> None:
    canonical = canonical_rotation("casabra")
    assert canonical_rotation(canonical) == canonical


def test_generate_code_retries_and_canonicalizes() -> None:
    characters = iter("0000006cd8k1")

    def choose(alphabet: str) -> str:
        return next(characters)

    assert generate_code(choose=choose) == "1c6cd8k"


@pytest.mark.parametrize("code", ["", "abraca", "abracass", "0000000", "abraca!"])
def test_invalid_code(code: str) -> None:
    assert not is_valid_code(code)


def test_single_character_substitutions() -> None:
    code = "abracas"
    for i, original in enumerate(code):
        for replacement in ALPHABET:
            if replacement != original:
                changed = code[:i] + replacement + code[i + 1 :]
                assert not is_valid_code(changed), changed


def test_generate_code_stops_after_ten_attempts() -> None:
    characters = iter("000000" * 10 + "abraca")

    def choose(alphabet: str) -> str:
        return next(characters)

    with pytest.raises(RuntimeError, match="valid code"):
        generate_code(choose=choose)

    assert next(characters) == "a"
