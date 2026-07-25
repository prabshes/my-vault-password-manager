import pytest

from core.exceptions import EntryNotFoundError
from core.vault import Vault


def test_new_vault_is_empty():
    vault = Vault()

    assert vault.is_empty() is True
    assert vault.count() == 0


def test_add_entry_creates_password_entry():
    vault = Vault()

    entry = vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    assert vault.count() == 1
    assert entry.title == "Example"
    assert entry.website == "https://example.com"
    assert entry.username == "test-user"
    assert entry.password == "TestPassword123!"


def test_add_entry_strips_text_fields():
    vault = Vault()

    entry = vault.add_entry(
        title="  Example  ",
        website="  https://example.com  ",
        username="  test-user  ",
        password="TestPassword123!",
        notes="  Test notes  ",
    )

    assert entry.title == "Example"
    assert entry.website == "https://example.com"
    assert entry.username == "test-user"
    assert entry.notes == "Test notes"


def test_add_entry_does_not_strip_password():
    vault = Vault()

    entry = vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="  TestPassword123!  ",
    )

    assert entry.password == "  TestPassword123!  "


def test_add_entry_uses_website_when_title_is_blank():
    vault = Vault()

    entry = vault.add_entry(
        title="   ",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    assert entry.title == "https://example.com"


def test_add_entry_uses_untitled_when_title_and_website_are_blank():
    vault = Vault()

    entry = vault.add_entry(
        title="   ",
        website="   ",
        username="test-user",
        password="TestPassword123!",
    )

    assert entry.title == "Untitled"


def test_get_entry_returns_matching_entry():
    vault = Vault()

    added_entry = vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    found_entry = vault.get_entry(added_entry.id)

    assert found_entry is added_entry


def test_get_entry_missing_id_raises_error():
    vault = Vault()

    with pytest.raises(
        EntryNotFoundError,
        match="Password entry not found.",
    ):
        vault.get_entry("missing-entry-id")


def test_update_entry_changes_allowed_fields():
    vault = Vault()

    entry = vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
        notes="Original notes",
        favorite=False,
    )

    updated_entry = vault.update_entry(
        entry.id,
        title="Updated Example",
        username="updated-user",
        favorite=True,
    )

    assert updated_entry.id == entry.id
    assert updated_entry.title == "Updated Example"
    assert updated_entry.username == "updated-user"
    assert updated_entry.favorite is True
    assert updated_entry.website == "https://example.com"
    assert updated_entry.password == "TestPassword123!"
    assert updated_entry.notes == "Original notes"


def test_update_entry_ignores_unknown_fields():
    vault = Vault()

    entry = vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    updated_entry = vault.update_entry(
        entry.id,
        title="Updated Example",
        unknown_field="ignored",
    )

    assert updated_entry.title == "Updated Example"
    assert not hasattr(updated_entry, "unknown_field")


def test_update_entry_ignores_none_values():
    vault = Vault()

    entry = vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    updated_entry = vault.update_entry(
        entry.id,
        title=None,
        username=None,
    )

    assert updated_entry.title == "Example"
    assert updated_entry.username == "test-user"


def test_update_entry_refreshes_updated_at():
    vault = Vault()

    entry = vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    original_updated_at = entry.updated_at

    updated_entry = vault.update_entry(
        entry.id,
        title="Updated Example",
    )

    assert updated_entry.updated_at != original_updated_at


def test_delete_entry_removes_matching_entry():
    vault = Vault()

    entry = vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    vault.delete_entry(entry.id)

    assert vault.count() == 0
    assert vault.is_empty() is True


def test_delete_entry_missing_id_raises_error():
    vault = Vault()

    with pytest.raises(
        EntryNotFoundError,
        match="Password entry not found.",
    ):
        vault.delete_entry("missing-entry-id")


def test_update_entry_missing_id_raises_error():
    vault = Vault()

    with pytest.raises(
        EntryNotFoundError,
        match="Password entry not found.",
    ):
        vault.update_entry(
            "missing-entry-id",
            title="Updated Example",
        )


def test_search_matches_title_website_username_and_notes():
    vault = Vault()

    vault.add_entry(
        title="GitHub",
        website="https://github.com",
        username="test-user",
        password="TestPassword123!",
        notes="Development account",
    )

    assert len(vault.search("GitHub")) == 1
    assert len(vault.search("github.com")) == 1
    assert len(vault.search("test-user")) == 1
    assert len(vault.search("Development")) == 1


def test_search_is_case_insensitive():
    vault = Vault()

    vault.add_entry(
        title="GitHub",
        website="https://github.com",
        username="test-user",
        password="TestPassword123!",
    )

    results = vault.search("gItHuB")

    assert len(results) == 1
    assert results[0].title == "GitHub"


def test_search_does_not_match_password():
    vault = Vault()

    vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="UniqueSecretPassword123!",
    )

    results = vault.search("UniqueSecretPassword123!")

    assert results == []


def test_list_entries_places_favorites_first():
    vault = Vault()

    vault.add_entry(
        title="Alpha",
        website="https://alpha.example.com",
        username="alpha-user",
        password="TestPassword123!",
        favorite=False,
    )

    vault.add_entry(
        title="Zulu",
        website="https://zulu.example.com",
        username="zulu-user",
        password="TestPassword123!",
        favorite=True,
    )

    entries = vault.list_entries()

    assert entries[0].title == "Zulu"
    assert entries[0].favorite is True
    assert entries[1].title == "Alpha"
    assert entries[1].favorite is False


def test_list_entries_sorts_titles_alphabetically():
    vault = Vault()

    vault.add_entry(
        title="Zulu",
        website="https://zulu.example.com",
        username="zulu-user",
        password="TestPassword123!",
    )

    vault.add_entry(
        title="alpha",
        website="https://alpha.example.com",
        username="alpha-user",
        password="TestPassword123!",
    )

    vault.add_entry(
        title="Bravo",
        website="https://bravo.example.com",
        username="bravo-user",
        password="TestPassword123!",
    )

    titles = [entry.title for entry in vault.list_entries()]

    assert titles == ["alpha", "Bravo", "Zulu"]


def test_empty_search_returns_sorted_entries():
    vault = Vault()

    vault.add_entry(
        title="Zulu",
        website="https://zulu.example.com",
        username="zulu-user",
        password="TestPassword123!",
    )

    vault.add_entry(
        title="Alpha",
        website="https://alpha.example.com",
        username="alpha-user",
        password="TestPassword123!",
        favorite=True,
    )

    results = vault.search("   ")

    assert [entry.title for entry in results] == ["Alpha", "Zulu"]


def test_list_entries_returns_copy():
    vault = Vault()

    vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    entries = vault.list_entries()
    entries.clear()

    assert vault.count() == 1


def test_to_json_contains_password_entries():
    vault = Vault()

    entry = vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
        notes="Test entry",
        favorite=True,
    )

    json_data = vault.to_json()

    assert '"passwords"' in json_data
    assert entry.id in json_data
    assert '"title": "Example"' in json_data
    assert '"favorite": true' in json_data


def test_from_json_restores_password_entries():
    original_vault = Vault()

    original_entry = original_vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
        notes="Test entry",
        favorite=True,
    )

    restored_vault = Vault.from_json(original_vault.to_json())
    restored_entries = restored_vault.list_entries()

    assert restored_vault.count() == 1
    assert restored_entries[0].id == original_entry.id
    assert restored_entries[0].title == "Example"
    assert restored_entries[0].website == "https://example.com"
    assert restored_entries[0].username == "test-user"
    assert restored_entries[0].password == "TestPassword123!"
    assert restored_entries[0].notes == "Test entry"
    assert restored_entries[0].favorite is True


def test_from_json_with_missing_passwords_list_creates_empty_vault():
    vault = Vault.from_json("{}")

    assert vault.is_empty() is True
    assert vault.count() == 0


def test_json_round_trip_preserves_timestamps():
    original_vault = Vault()

    original_entry = original_vault.add_entry(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="TestPassword123!",
    )

    restored_vault = Vault.from_json(original_vault.to_json())
    restored_entry = restored_vault.list_entries()[0]

    assert restored_entry.created_at == original_entry.created_at
    assert restored_entry.updated_at == original_entry.updated_at
