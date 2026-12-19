from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from secrets import compare_digest

from cryptography.exceptions import InvalidTag

from core.constants import DEFAULT_VAULT_PATH
from core.crypto import (
    decrypt,
    derive_key,
    encrypt,
    generate_nonce,
    generate_salt,
)
from core.exceptions import VaultLockedError
from core.generator import generate_password
from core.storage import load_vault, save_vault
from core.validation import validate_master_password
from core.vault import Vault


class VaultManager:
    """Coordinates the vault, cryptography and storage layers."""

    def __init__(self, filename: str | Path = DEFAULT_VAULT_PATH):
        self.filename = Path(filename)
        self._vault: Vault | None = None
        self._key: bytes | None = None
        self._salt: bytes | None = None

    @property
    def is_unlocked(self) -> bool:
        return self._vault is not None and self._key is not None

    @property
    def vault(self) -> Vault:
        self._require_unlocked()
        return self._vault  # type: ignore[return-value]

    def vault_exists(self) -> bool:
        return self.filename.exists()

    def create_vault(
        self,
        password: str,
        overwrite: bool = False,
    ) -> Vault:

        valid, message = validate_master_password(password)

        if not valid:
            raise ValueError(message)
        if self.vault_exists() and not overwrite:
            raise FileExistsError(
                "A vault already exists. Unlock it or allow overwrite."
            )

        salt = generate_salt()
        key = derive_key(password, salt)
        vault = Vault()
        self._write_vault(vault, key, salt)

        self._salt = salt
        self._key = key
        self._vault = vault
        return vault

    def unlock(self, password: str) -> Vault:
        vault_data = load_vault(self.filename)

        key = derive_key(password, vault_data["salt"])

        try:
            json_data = decrypt(
                vault_data["ciphertext"],
                key,
                vault_data["nonce"],
            )
        except InvalidTag as error:
            raise ValueError("Incorrect master password or corrupted vault.") from error

        self._vault = Vault.from_json(json_data)
        self._key = key
        self._salt = vault_data["salt"]

        return self._vault

    def _write_vault(self, vault: Vault, key: bytes, salt: bytes) -> None:
        nonce = generate_nonce()
        ciphertext = encrypt(vault.to_json(), key, nonce)
        save_vault(self.filename, salt, nonce, ciphertext)

    def save(self) -> None:
        vault = self.vault
        if self._key is None or self._salt is None:
            raise VaultLockedError("The vault is locked.")
        self._write_vault(vault, self._key, self._salt)

    def lock(self) -> None:
        self._vault = None
        self._key = None
        self._salt = None

    def verify_master_password(self, password: str) -> bool:
        """Verify a password against the current vault encryption key."""

        self._require_unlocked()

        if not isinstance(password, str) or not password:
            return False

        candidate_key = derive_key(
            password,
            self._salt,
        )

        return compare_digest(candidate_key, self._key)

    def change_master_password(self, new_password: str) -> None:
        """Safely re-encrypt the vault using a new master password."""

        self._require_unlocked()

        valid, message = validate_master_password(new_password)

        if not valid:
            raise ValueError(message)

        new_salt = generate_salt()
        new_key = derive_key(new_password, new_salt)
        self._write_vault(self.vault, new_key, new_salt)

        # Update in-memory state only after saving succeeds.
        self._salt = new_salt
        self._key = new_key

    @contextmanager
    def _autosave(self, *, edit_id: str | None = None) -> Iterator[Vault]:
        """Restore the live vault if an entry change cannot be saved."""
        vault = self.vault
        # Add and delete change membership. Only update mutates an entry in place.
        entries = vault.passwords.copy()
        edited = vault.get_entry(edit_id) if edit_id is not None else None
        previous = vars(edited).copy() if edited is not None else {}
        try:
            yield vault
            self.save()
        except Exception:
            vault.passwords[:] = entries
            if edited is not None:
                vars(edited).update(previous)
            raise

    def add_password(self, **entry_data):
        with self._autosave() as vault:
            return vault.add_entry(**entry_data)

    def update_password(self, entry_id: str, **changes):
        with self._autosave(edit_id=entry_id) as vault:
            return vault.update_entry(entry_id, **changes)

    def delete_password(self, entry_id: str) -> None:
        with self._autosave() as vault:
            vault.delete_entry(entry_id)

    def search_passwords(self, query: str):
        return self.vault.search(query)

    def list_passwords(self):
        return self.vault.list_entries()

    @staticmethod
    def generate_password(
        length: int = 20,
        include_symbols: bool = True,
    ) -> str:
        return generate_password(length, include_symbols)

    def _require_unlocked(self) -> None:
        if not self.is_unlocked:
            raise VaultLockedError("The vault is locked.")
