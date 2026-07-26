import pytest
from cryptography.exceptions import InvalidTag

from core.constants import KEY_LENGTH, NONCE_LENGTH, SALT_LENGTH
from core.crypto import (
    decrypt,
    derive_key,
    encrypt,
    generate_nonce,
    generate_salt,
)

MASTER_PASSWORD = "correct-horse-test"


def test_generate_salt_returns_correct_length():
    salt = generate_salt()

    assert isinstance(salt, bytes)
    assert len(salt) == SALT_LENGTH


def test_generate_nonce_returns_correct_length():
    nonce = generate_nonce()

    assert isinstance(nonce, bytes)
    assert len(nonce) == NONCE_LENGTH


def test_generated_salts_are_not_all_identical():
    salts = {generate_salt() for _ in range(5)}

    assert len(salts) > 1


def test_generated_nonces_are_not_all_identical():
    nonces = {generate_nonce() for _ in range(5)}

    assert len(nonces) > 1


def test_derive_key_returns_correct_length():
    salt = generate_salt()

    key = derive_key(MASTER_PASSWORD, salt)

    assert isinstance(key, bytes)
    assert len(key) == KEY_LENGTH


def test_derive_key_is_consistent_for_same_password_and_salt():
    salt = generate_salt()

    first_key = derive_key(MASTER_PASSWORD, salt)
    second_key = derive_key(MASTER_PASSWORD, salt)

    assert first_key == second_key


def test_different_salts_produce_different_keys():
    first_salt = generate_salt()
    second_salt = generate_salt()

    first_key = derive_key(MASTER_PASSWORD, first_salt)
    second_key = derive_key(MASTER_PASSWORD, second_salt)

    assert first_key != second_key


def test_different_passwords_produce_different_keys():
    salt = generate_salt()

    first_key = derive_key("correct-horse-test", salt)
    second_key = derive_key("different-password-test", salt)

    assert first_key != second_key


def test_derive_key_rejects_empty_password():
    salt = generate_salt()

    with pytest.raises(
        ValueError,
        match="Master password cannot be empty.",
    ):
        derive_key("", salt)


def test_encrypt_and_decrypt_round_trip():
    salt = generate_salt()
    nonce = generate_nonce()
    key = derive_key(MASTER_PASSWORD, salt)
    plaintext = "Hello from My Vault!"

    ciphertext = encrypt(plaintext, key, nonce)
    decrypted_text = decrypt(ciphertext, key, nonce)

    assert decrypted_text == plaintext


def test_encrypt_returns_bytes():
    salt = generate_salt()
    nonce = generate_nonce()
    key = derive_key(MASTER_PASSWORD, salt)

    ciphertext = encrypt(
        "Test plaintext",
        key,
        nonce,
    )

    assert isinstance(ciphertext, bytes)


def test_ciphertext_is_different_from_plaintext():
    salt = generate_salt()
    nonce = generate_nonce()
    key = derive_key(MASTER_PASSWORD, salt)
    plaintext = "Test plaintext"

    ciphertext = encrypt(plaintext, key, nonce)

    assert ciphertext != plaintext.encode("utf-8")


def test_encrypt_and_decrypt_support_unicode_text():
    salt = generate_salt()
    nonce = generate_nonce()
    key = derive_key(MASTER_PASSWORD, salt)
    plaintext = "Password notes: café 🔐 日本語"

    ciphertext = encrypt(plaintext, key, nonce)
    decrypted_text = decrypt(ciphertext, key, nonce)

    assert decrypted_text == plaintext


def test_decrypt_with_wrong_key_raises_invalid_tag():
    salt = generate_salt()
    nonce = generate_nonce()

    correct_key = derive_key(MASTER_PASSWORD, salt)
    wrong_key = derive_key("different-password-test", salt)

    ciphertext = encrypt(
        "Secret test data",
        correct_key,
        nonce,
    )

    with pytest.raises(InvalidTag):
        decrypt(ciphertext, wrong_key, nonce)


def test_decrypt_with_wrong_nonce_raises_invalid_tag():
    salt = generate_salt()
    correct_nonce = generate_nonce()
    wrong_nonce = generate_nonce()
    key = derive_key(MASTER_PASSWORD, salt)

    ciphertext = encrypt(
        "Secret test data",
        key,
        correct_nonce,
    )

    with pytest.raises(InvalidTag):
        decrypt(ciphertext, key, wrong_nonce)


def test_modified_ciphertext_raises_invalid_tag():
    salt = generate_salt()
    nonce = generate_nonce()
    key = derive_key(MASTER_PASSWORD, salt)

    ciphertext = encrypt(
        "Secret test data",
        key,
        nonce,
    )

    modified_ciphertext = bytearray(ciphertext)
    modified_ciphertext[0] ^= 1

    with pytest.raises(InvalidTag):
        decrypt(
            bytes(modified_ciphertext),
            key,
            nonce,
        )


def test_same_plaintext_with_different_nonces_produces_different_ciphertext():
    salt = generate_salt()
    first_nonce = generate_nonce()
    second_nonce = generate_nonce()
    key = derive_key(MASTER_PASSWORD, salt)
    plaintext = "Secret test data"

    first_ciphertext = encrypt(
        plaintext,
        key,
        first_nonce,
    )

    second_ciphertext = encrypt(
        plaintext,
        key,
        second_nonce,
    )

    assert first_ciphertext != second_ciphertext
