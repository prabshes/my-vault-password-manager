"""Tests for core validation functions."""

from core.validation import (
    MIN_GENERATED_PASSWORD_LENGTH,
    MIN_MASTER_PASSWORD_LENGTH,
    validate_master_password,
    validate_password_length,
)


def test_empty_master_password_is_rejected() -> None:
    valid, message = validate_master_password("")

    assert valid is False
    assert message == "Master password cannot be empty."


def test_short_master_password_is_rejected() -> None:
    password = "a" * (MIN_MASTER_PASSWORD_LENGTH - 1)

    valid, message = validate_master_password(password)

    assert valid is False
    assert str(MIN_MASTER_PASSWORD_LENGTH) in message


def test_minimum_length_master_password_is_accepted() -> None:
    password = "a" * MIN_MASTER_PASSWORD_LENGTH

    valid, message = validate_master_password(password)

    assert valid is True
    assert message == ""


def test_long_master_password_is_accepted() -> None:
    valid, message = validate_master_password(
        "this-is-a-strong-master-password"
    )

    assert valid is True
    assert message == ""


def test_short_generated_password_length_is_rejected() -> None:
    length = MIN_GENERATED_PASSWORD_LENGTH - 1

    valid, message = validate_password_length(length)

    assert valid is False
    assert str(MIN_GENERATED_PASSWORD_LENGTH) in message


def test_minimum_generated_password_length_is_accepted() -> None:
    valid, message = validate_password_length(
        MIN_GENERATED_PASSWORD_LENGTH
    )

    assert valid is True
    assert message == ""


def test_long_generated_password_length_is_accepted() -> None:
    valid, message = validate_password_length(32)

    assert valid is True
    assert message == ""
