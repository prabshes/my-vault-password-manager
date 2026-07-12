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
