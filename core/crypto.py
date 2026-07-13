import os

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from core.constants import (
    KEY_LENGTH,
    NONCE_LENGTH,
    PBKDF2_ITERATIONS,
    SALT_LENGTH,
)


def generate_salt() -> bytes:
    """Generate a secure random salt."""
    return os.urandom(SALT_LENGTH)


def generate_nonce() -> bytes:
    """Generate a fresh AES-GCM nonce."""
    return os.urandom(NONCE_LENGTH)


def derive_key(password: str, salt: bytes) -> bytes:
    """Derive a 256-bit key from a master password."""

    if not password:
        raise ValueError("Master password cannot be empty.")

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_LENGTH,
        salt=salt,
        iterations=PBKDF2_ITERATIONS,
    )

    return kdf.derive(password.encode("utf-8"))


def encrypt(plaintext: str, key: bytes, nonce: bytes) -> bytes:
    """Encrypt UTF-8 text using AES-256-GCM."""

    aesgcm = AESGCM(key)

    return aesgcm.encrypt(
        nonce,
        plaintext.encode("utf-8"),
        None,
    )


def decrypt(ciphertext: bytes, key: bytes, nonce: bytes) -> str:
    """Decrypt AES-256-GCM ciphertext into UTF-8 text."""

    aesgcm = AESGCM(key)

    plaintext = aesgcm.decrypt(
        nonce,
        ciphertext,
        None,
    )

    return plaintext.decode("utf-8")
