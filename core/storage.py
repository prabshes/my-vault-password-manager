import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from core.constants import (
    MAGIC,
    NONCE_LENGTH,
    SALT_LENGTH,
    VERSION,
)
from core.exceptions import (
    InvalidVaultError,
    UnsupportedVaultVersionError,
)


HEADER_LENGTH = len(MAGIC) + 1 + SALT_LENGTH + NONCE_LENGTH


def save_vault(
    filename: str | Path,
    salt: bytes,
    nonce: bytes,
    ciphertext: bytes,
) -> None:
    """Safely save an encrypted vault to disk."""

    path = Path(filename)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)

    if len(salt) != SALT_LENGTH:
        raise ValueError("Invalid salt length.")

    if len(nonce) != NONCE_LENGTH:
        raise ValueError("Invalid nonce length.")

    payload = (
        MAGIC
        + bytes([VERSION])
        + salt
        + nonce
        + ciphertext
    )

    # A private, unique name in the same directory keeps replacement atomic.
    temporary_path = None
    try:
        with NamedTemporaryFile(
            dir=path.parent, prefix=f".{path.name}.", suffix=".dat.tmp", delete=False
        ) as file:
            temporary_path = Path(file.name)
            file.write(payload)
            file.flush()
            os.fsync(file.fileno())

        os.replace(temporary_path, path)
    except BaseException:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise


def load_vault(filename: str | Path) -> dict:
    """Load and validate an encrypted vault file."""

    path = Path(filename)

    if not path.exists():
        raise FileNotFoundError(f"Vault not found: {path}")

    data = path.read_bytes()

    if len(data) <= HEADER_LENGTH:
        raise InvalidVaultError("Vault file is incomplete.")

    magic = data[:4]
    version = data[4]

    if magic != MAGIC:
        raise InvalidVaultError("Invalid vault file header.")

    if version != VERSION:
        raise UnsupportedVaultVersionError(
            f"Unsupported vault version: {version}"
        )

    salt_start = 5
    salt_end = salt_start + SALT_LENGTH

    nonce_start = salt_end
    nonce_end = nonce_start + NONCE_LENGTH

    return {
        "magic": magic,
        "version": version,
        "salt": data[salt_start:salt_end],
        "nonce": data[nonce_start:nonce_end],
        "ciphertext": data[nonce_end:],
    }
