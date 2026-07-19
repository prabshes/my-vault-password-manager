import pytest

from core.exceptions import VaultLockedError
from core.manager import VaultManager


def test_new_manager_starts_locked(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")

    assert manager.is_unlocked is False


def test_accessing_vault_while_locked_raises_error(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")

    with pytest.raises(VaultLockedError, match="The vault is locked."):
        _ = manager.vault


def test_save_while_locked_raises_error(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")

    with pytest.raises(VaultLockedError, match="The vault is locked."):
        manager.save()


def test_change_master_password_while_locked_raises_error(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")

    with pytest.raises(VaultLockedError, match="The vault is locked."):
        manager.change_master_password("new-master-password")


def test_add_password_while_locked_raises_error(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")

    with pytest.raises(VaultLockedError, match="The vault is locked."):
        manager.add_password(
            title="Example",
            website="https://example.com",
            username="test-user",
            password="TestPassword123!",
        )


def test_update_password_while_locked_raises_error(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")

    with pytest.raises(VaultLockedError, match="The vault is locked."):
        manager.update_password(
            "missing-entry-id",
            title="Updated Example",
        )


def test_delete_password_while_locked_raises_error(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")

    with pytest.raises(VaultLockedError, match="The vault is locked."):
        manager.delete_password("missing-entry-id")


def test_search_passwords_while_locked_raises_error(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")

    with pytest.raises(VaultLockedError, match="The vault is locked."):
        manager.search_passwords("example")


def test_list_passwords_while_locked_raises_error(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")

    with pytest.raises(VaultLockedError, match="The vault is locked."):
        manager.list_passwords()


MASTER_PASSWORD = "correct-horse-test"


def test_create_vault_creates_file(tmp_path):
    vault_path = tmp_path / "vault.dat"
    manager = VaultManager(vault_path)

    manager.create_vault(MASTER_PASSWORD)

    assert vault_path.exists()


def test_manager_remains_unlocked_after_creating_vault(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")

    manager.create_vault(MASTER_PASSWORD)

    assert manager.is_unlocked is True


def test_newly_created_vault_is_empty(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")

    manager.create_vault(MASTER_PASSWORD)

    assert manager.vault.is_empty() is True
    assert manager.vault.count() == 0


def test_create_vault_rejects_short_master_password(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")

    with pytest.raises(
        ValueError,
        match="Master password must contain at least 12 characters.",
    ):
        manager.create_vault("too-short")

    assert manager.vault_exists() is False
    assert manager.is_unlocked is False


def test_create_vault_protects_existing_file(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)
    manager.lock()

    with pytest.raises(
        FileExistsError,
        match="A vault already exists. Unlock it or allow overwrite.",
    ):
        manager.create_vault("another-valid-password")


def test_create_vault_allows_overwrite_when_enabled(tmp_path):
    vault_path = tmp_path / "vault.dat"
    manager = VaultManager(vault_path)

    manager.create_vault(MASTER_PASSWORD)
    manager.lock()

    manager.create_vault(
        "another-valid-password",
        overwrite=True,
    )

    assert manager.is_unlocked is True
    assert manager.vault.is_empty() is True


def test_unlock_succeeds_with_correct_password(tmp_path):
    vault_path = tmp_path / "vault.dat"

    creator = VaultManager(vault_path)
    creator.create_vault(MASTER_PASSWORD)
    creator.lock()

    manager = VaultManager(vault_path)
    manager.unlock(MASTER_PASSWORD)

    assert manager.is_unlocked is True
    assert manager.vault.is_empty() is True


def test_unlock_with_wrong_password_raises_error_and_stays_locked(tmp_path):
    vault_path = tmp_path / "vault.dat"

    creator = VaultManager(vault_path)
    creator.create_vault(MASTER_PASSWORD)
    creator.lock()

    manager = VaultManager(vault_path)

    with pytest.raises(
        ValueError,
        match="Incorrect master password or corrupted vault.",
    ):
        manager.unlock("wrong-password-test")

    assert manager.is_unlocked is False
