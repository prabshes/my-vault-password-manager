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


def load_vault(filename):
    """
    Load an encrypted vault from disk.
    """

    with open(filename, "rb") as vault:

        data = vault.read()

    magic = data[:4]

    version = data[4]

    salt = data[5:21]

    nonce = data[21:33]

    ciphertext = data[33:]

    return {
        "magic": magic,
        "version": version,
        "salt": salt,
        "nonce": nonce,
        "ciphertext": ciphertext,
    }
