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
