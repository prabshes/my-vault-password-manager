MAGIC = b"PVM1"
VERSION = 1


def save_vault(filename, salt, nonce, ciphertext):
    """
    Save the encrypted vault to a file.
    """

    with open(filename, "wb") as vault:

        # Magic header
        vault.write(MAGIC)

        # Version
        vault.write(bytes([VERSION]))

        # Salt
        vault.write(salt)

        # Nonce
        vault.write(nonce)

        # Ciphertext
        vault.write(ciphertext)
