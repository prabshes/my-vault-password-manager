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
