from pathlib import Path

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
from core.vault import Vault
from core.validation import validate_master_password
from secrets import compare_digest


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

        self._salt = generate_salt()
        self._key = derive_key(password, self._salt)
        self._vault = Vault()

        self.save()
        return self._vault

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

    def save(self) -> None:
        self._require_unlocked()

        nonce = generate_nonce()

        ciphertext = encrypt(
            self.vault.to_json(),
            self._key,  # type: ignore[arg-type]
            nonce,
        )

        save_vault(
            self.filename,
            self._salt,  # type: ignore[arg-type]
            nonce,
            ciphertext,
        )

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
        new_nonce = generate_nonce()

        ciphertext = encrypt(
            self.vault.to_json(),
            new_key,
            new_nonce,
        )

        save_vault(
            self.filename,
            new_salt,
            new_nonce,
            ciphertext,
        )

        # Update in-memory state only after saving succeeds.
        self._salt = new_salt
        self._key = new_key

    def add_password(self, **entry_data):
        entry = self.vault.add_entry(**entry_data)
        self.save()
        return entry

    def update_password(self, entry_id: str, **changes):
        entry = self.vault.update_entry(entry_id, **changes)
        self.save()
        return entry

    def delete_password(self, entry_id: str) -> None:
        self.vault.delete_entry(entry_id)
        self.save()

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
