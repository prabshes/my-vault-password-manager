import pytest

from core.exceptions import EntryNotFoundError, VaultLockedError
from core.manager import VaultManager
from core.models import PasswordEntry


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
NEW_MASTER_PASSWORD = "new-correct-horse-test"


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


def test_add_password_returns_password_entry(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    entry = manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )
    assert entry.title == "Example"
    assert entry.website == "https://example.com"
    assert entry.username == "test-user"
    assert entry.password == "TestPassword123!"

    assert isinstance(entry, PasswordEntry)


def test_added_password_appears_in_list(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    entry = manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    entries = manager.list_passwords()

    assert len(entries) == 1
    assert entries[0].id == entry.id


def test_add_password_is_automatically_saved(tmp_path):
    vault_path = tmp_path / "vault.dat"

    manager = VaultManager(vault_path)
    manager.create_vault(MASTER_PASSWORD)

    entry = manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    manager.lock()

    reopened_manager = VaultManager(vault_path)
    reopened_manager.unlock(MASTER_PASSWORD)

    entries = reopened_manager.list_passwords()

    assert len(entries) == 1
    assert entries[0].id == entry.id


def test_update_password_changes_entry(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    entry = manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    updated_entry = manager.update_password(
        entry.id,
        title="Updated Example",
        username="updated-user",
    )

    assert updated_entry.id == entry.id
    assert updated_entry.title == "Updated Example"
    assert updated_entry.username == "updated-user"


def test_update_password_is_automatically_saved(tmp_path):
    vault_path = tmp_path / "vault.dat"

    manager = VaultManager(vault_path)
    manager.create_vault(MASTER_PASSWORD)

    entry = manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    manager.update_password(
        entry.id,
        title="Updated Example",
    )

    manager.lock()

    reopened_manager = VaultManager(vault_path)
    reopened_manager.unlock(MASTER_PASSWORD)

    entries = reopened_manager.list_passwords()

    assert len(entries) == 1
    assert entries[0].title == "Updated Example"


def test_delete_password_removes_entry(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    entry = manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    manager.delete_password(entry.id)

    assert manager.list_passwords() == []


def test_delete_password_is_automatically_saved(tmp_path):
    vault_path = tmp_path / "vault.dat"

    manager = VaultManager(vault_path)
    manager.create_vault(MASTER_PASSWORD)

    entry = manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    manager.delete_password(entry.id)
    manager.lock()

    reopened_manager = VaultManager(vault_path)
    reopened_manager.unlock(MASTER_PASSWORD)

    assert reopened_manager.list_passwords() == []


def test_update_missing_password_raises_error(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    with pytest.raises(
        EntryNotFoundError,
        match="Password entry not found.",
    ):
        manager.update_password(
            "missing-entry-id",
            title="Updated Example",
        )


def test_delete_missing_password_raises_error(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    with pytest.raises(
        EntryNotFoundError,
        match="Password entry not found.",
    ):
        manager.delete_password("missing-entry-id")


def test_search_passwords_finds_matching_fields(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    manager.add_password(
        title="GitHub",
        website="https://github.com",
        username="prabin-test",
        password="TestPassword123!",
        notes="Development account",
    )

    assert len(manager.search_passwords("GitHub")) == 1
    assert len(manager.search_passwords("github.com")) == 1
    assert len(manager.search_passwords("prabin-test")) == 1
    assert len(manager.search_passwords("Development")) == 1


def test_search_passwords_is_case_insensitive(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    manager.add_password(
        title="GitHub",
        website="https://github.com",
        username="test-user",
        password="TestPassword123!",
    )

    results = manager.search_passwords("gItHuB")

    assert len(results) == 1
    assert results[0].title == "GitHub"


def test_search_passwords_does_not_search_password_values(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="UniqueSecretPassword123!",
    )

    results = manager.search_passwords("UniqueSecretPassword123!")

    assert results == []


def test_list_passwords_places_favorites_first(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    manager.add_password(
        title="Alpha",
        website="https://alpha.example.com",
        username="alpha-user",
        password="TestPassword123!",
        favorite=False,
    )

    manager.add_password(
        title="Zulu",
        website="https://zulu.example.com",
        username="zulu-user",
        password="TestPassword123!",
        favorite=True,
    )

    entries = manager.list_passwords()

    assert entries[0].title == "Zulu"
    assert entries[0].favorite is True
    assert entries[1].title == "Alpha"
    assert entries[1].favorite is False


def test_list_passwords_sorts_titles_alphabetically(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    manager.add_password(
        title="Zulu",
        website="https://zulu.example.com",
        username="zulu-user",
        password="TestPassword123!",
    )

    manager.add_password(
        title="alpha",
        website="https://alpha.example.com",
        username="alpha-user",
        password="TestPassword123!",
    )

    manager.add_password(
        title="Bravo",
        website="https://bravo.example.com",
        username="bravo-user",
        password="TestPassword123!",
    )

    titles = [entry.title for entry in manager.list_passwords()]

    assert titles == ["alpha", "Bravo", "Zulu"]


def test_empty_search_returns_sorted_entries(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    manager.add_password(
        title="Zulu",
        website="https://zulu.example.com",
        username="zulu-user",
        password="TestPassword123!",
    )

    manager.add_password(
        title="Alpha",
        website="https://alpha.example.com",
        username="alpha-user",
        password="TestPassword123!",
        favorite=True,
    )

    results = manager.search_passwords("   ")

    assert [entry.title for entry in results] == ["Alpha", "Zulu"]


def test_change_master_password_rejects_short_password(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault(MASTER_PASSWORD)

    with pytest.raises(
        ValueError,
        match="Master password must contain at least 12 characters.",
    ):
        manager.change_master_password("short")

    assert manager.is_unlocked is True


def test_change_master_password_preserves_vault_contents(tmp_path):
    vault_path = tmp_path / "vault.dat"

    manager = VaultManager(vault_path)
    manager.create_vault(MASTER_PASSWORD)

    entry = manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    manager.change_master_password(NEW_MASTER_PASSWORD)
    manager.lock()

    reopened_manager = VaultManager(vault_path)
    reopened_manager.unlock(NEW_MASTER_PASSWORD)

    entries = reopened_manager.list_passwords()

    assert len(entries) == 1
    assert entries[0].id == entry.id
    assert entries[0].title == "Example"


def test_old_password_fails_after_master_password_change(tmp_path):
    vault_path = tmp_path / "vault.dat"

    manager = VaultManager(vault_path)
    manager.create_vault(MASTER_PASSWORD)
    manager.change_master_password(NEW_MASTER_PASSWORD)
    manager.lock()

    reopened_manager = VaultManager(vault_path)

    with pytest.raises(
        ValueError,
        match="Incorrect master password or corrupted vault.",
    ):
        reopened_manager.unlock(MASTER_PASSWORD)

    assert reopened_manager.is_unlocked is False


def test_new_password_succeeds_after_master_password_change(tmp_path):
    vault_path = tmp_path / "vault.dat"

    manager = VaultManager(vault_path)
    manager.create_vault(MASTER_PASSWORD)
    manager.change_master_password(NEW_MASTER_PASSWORD)
    manager.lock()

    reopened_manager = VaultManager(vault_path)
    reopened_manager.unlock(NEW_MASTER_PASSWORD)

    assert reopened_manager.is_unlocked is True


def test_verify_correct_master_password(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault("original-master-password")

    assert manager.verify_master_password("original-master-password") is True


def test_verify_incorrect_master_password(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault("original-master-password")

    assert manager.verify_master_password("incorrect-password") is False


def test_verify_empty_master_password(tmp_path):
    manager = VaultManager(tmp_path / "vault.dat")
    manager.create_vault("original-master-password")

    assert manager.verify_master_password("") is False


def test_change_master_password_preserves_state_on_save_failure(tmp_path, monkeypatch):
    vault_path = tmp_path / "vault.dat"

    old_password = "original-master-password"
    new_password = "replacement-master-password"

    manager = VaultManager(vault_path)
    manager.create_vault(old_password)

    original_key = manager._key
    original_salt = manager._salt
    original_file = vault_path.read_bytes()

    def failing_save(*args, **kwargs):
        raise OSError("Simulated disk write failure")

    with monkeypatch.context() as patch:
        patch.setattr(
            "core.manager.save_vault",
            failing_save,
        )

        with pytest.raises(OSError):
            manager.change_master_password(new_password)

    assert manager.is_unlocked
    assert manager._key == original_key
    assert manager._salt == original_salt
    assert vault_path.read_bytes() == original_file

    assert manager.verify_master_password(old_password)
    assert not manager.verify_master_password(new_password)

    manager.lock()
    manager.unlock(old_password)

    assert manager.is_unlocked


def _fail_write(*args, **kwargs):
    raise OSError("Simulated disk write failure")


def test_failed_creation_keeps_new_manager_locked(tmp_path, monkeypatch):
    manager = VaultManager(tmp_path / "vault.dat")
    monkeypatch.setattr("core.manager.save_vault", _fail_write)

    with pytest.raises(OSError, match="Simulated"):
        manager.create_vault(MASTER_PASSWORD)

    assert not manager.is_unlocked
    assert not manager.vault_exists()


@pytest.mark.parametrize("operation", ["add", "update", "delete", "overwrite"])
def test_failed_write_preserves_live_and_saved_entries(tmp_path, monkeypatch, operation):
    path = tmp_path / "vault.dat"
    manager = VaultManager(path)
    vault = manager.create_vault(MASTER_PASSWORD)
    first = manager.add_password(title="First", website="", username="demo", password="one")
    manager.add_password(title="Second", website="", username="demo", password="two")
    before = vault.to_json()
    original_file = path.read_bytes()

    with monkeypatch.context() as patch:
        patch.setattr("core.manager.save_vault", _fail_write)
        with pytest.raises(OSError, match="Simulated"):
            if operation == "add":
                manager.add_password(title="Third", website="", username="", password="three")
            elif operation == "update":
                manager.update_password(first.id, password="changed", favorite=True)
            elif operation == "delete":
                manager.delete_password(first.id)
            else:
                manager.create_vault("another-test-password", overwrite=True)

    assert manager.vault is vault
    assert vault.get_entry(first.id) is first
    assert vault.to_json() == before
    assert path.read_bytes() == original_file

    # A later save, including a CLI save on exit, must not replay the failed change.
    manager.save()
    manager.lock()
    assert manager.unlock(MASTER_PASSWORD).to_json() == before
