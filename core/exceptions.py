class VaultError(Exception):
    """Base exception for password vault errors."""


class InvalidVaultError(VaultError):
    """Raised when the vault file is invalid or corrupted."""


class UnsupportedVaultVersionError(VaultError):
    """Raised when the vault version is unsupported."""


class VaultLockedError(VaultError):
    """Raised when an operation requires an unlocked vault."""


class EntryNotFoundError(VaultError):
    """Raised when a password entry cannot be found."""
