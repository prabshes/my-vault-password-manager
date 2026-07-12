from core.crypto import decrypt
from core.storage import load_vault
from core.vault import Vault
from core.crypto import (
    generate_salt,
    generate_nonce,
    derive_key,
    encrypt,
)

from core.storage import save_vault


def create_vault(password, plaintext):
    """
    Create a new encrypted vault.
    """

    salt = generate_salt()

    nonce = generate_nonce()

    key = derive_key(password, salt)

    ciphertext = encrypt(plaintext, key, nonce)

    save_vault(
        "data/vault.dat",
        salt,
        nonce,
        ciphertext,
    )

    return {
        "salt": salt,
        "nonce": nonce,
        "key": key,
        "ciphertext": ciphertext,
    }


def unlock_vault(password):
    """
    Load and decrypt the vault.
    """

    vault_data = load_vault("data/vault.dat")

    # Verify file header
    if vault_data["magic"] != b"PVM1":
        raise ValueError("Invalid vault file.")

    if vault_data["version"] != 1:
        raise ValueError("Unsupported vault version.")

    # Regenerate encryption key
    key = derive_key(
        password,
        vault_data["salt"]
    )

    # Decrypt vault
    json_data = decrypt(
        vault_data["ciphertext"],
        key,
        vault_data["nonce"]
    )

    # Rebuild Vault object
    vault = Vault.from_json(json_data)

    return vault
