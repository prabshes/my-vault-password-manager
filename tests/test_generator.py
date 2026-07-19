"""Tests for secure password generation."""

import string

import pytest

from core.generator import generate_password
from core.manager import VaultManager
from core.validation import MIN_GENERATED_PASSWORD_LENGTH


SYMBOLS = "!@#$%^&*()-_=+[]{}"


def test_default_password_length_is_20() -> None:
    password = generate_password()

    assert len(password) == 20


@pytest.mark.parametrize("length", [12, 16, 20, 32, 64])
def test_generated_password_has_requested_length(
    length: int,
) -> None:
    password = generate_password(length)

    assert len(password) == length


@pytest.mark.parametrize("length", [0, 1, 8, 11])
def test_short_password_length_is_rejected(
    length: int,
) -> None:
    with pytest.raises(
        ValueError,
        match="Password length must be at least 12",
    ):
        generate_password(length)


def test_password_contains_required_character_groups() -> None:
    password = generate_password(20)

    assert any(character.islower() for character in password)
    assert any(character.isupper() for character in password)
    assert any(character.isdigit() for character in password)
    assert any(character in SYMBOLS for character in password)


def test_password_without_symbols_contains_required_groups() -> None:
    password = generate_password(
        20,
        include_symbols=False,
    )

    assert any(character.islower() for character in password)
    assert any(character.isupper() for character in password)
    assert any(character.isdigit() for character in password)
    assert not any(character in SYMBOLS for character in password)


def test_password_only_uses_allowed_characters() -> None:
    password = generate_password(100)

    allowed_characters = (
        string.ascii_letters
        + string.digits
        + SYMBOLS
    )

    assert all(
        character in allowed_characters
        for character in password
    )


def test_multiple_passwords_are_not_all_identical() -> None:
    passwords = {
        generate_password(20)
        for _ in range(5)
    }

    assert len(passwords) > 1


def test_manager_generates_password() -> None:
    password = VaultManager.generate_password(
        length=24,
        include_symbols=False,
    )

    assert len(password) == 24
    assert not any(character in SYMBOLS for character in password)


def test_minimum_allowed_length_is_accepted() -> None:
    password = generate_password(
        MIN_GENERATED_PASSWORD_LENGTH
    )

    assert len(password) == MIN_GENERATED_PASSWORD_LENGTH
