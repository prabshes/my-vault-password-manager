import os



from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def generate_salt():
    """
    Generate a random 16-byte salt.
    """
    return os.urandom(16)

def generate_nonce():
    """
    Generate a random 12-byte nonce for AES-GCM.
    """
    return os.urandom(12)

def derive_key(password, salt):
    """
    Derive a 256-bit encryption key from the user's master password.
    """

    # Create the PBKDF2 key derivation function
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,          # 32 bytes = 256-bit key
        salt=salt,
        iterations=600000,
    )

    # Convert password to bytes and derive the key
    key = kdf.derive(password.encode())

    return key

def encrypt(plaintext, key, nonce):
    """
    Encrypt plaintext using AES-256-GCM.
    """

    # Create an AES-GCM cipher object
    aesgcm = AESGCM(key)

    # Convert plaintext to bytes and encrypt
    ciphertext = aesgcm.encrypt(
        nonce,
        plaintext.encode(),
        None
    )

    return ciphertext

def decrypt(ciphertext, key, nonce):
    """
    Decrypt ciphertext using AES-256-GCM.
    """

    # Create an AES-GCM cipher object
    aesgcm = AESGCM(key)

    # Decrypt and convert bytes back to a string
    plaintext = aesgcm.decrypt(
        nonce,
        ciphertext,
        None
    )

    return plaintext.decode()
