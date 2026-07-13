from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_VAULT_PATH = PROJECT_ROOT / "data" / "vault.dat"

MAGIC = b"PVM1"
VERSION = 1

SALT_LENGTH = 16
NONCE_LENGTH = 12
KEY_LENGTH = 32
PBKDF2_ITERATIONS = 600_000
