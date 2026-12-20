"""Check how the entry API handles incomplete form data."""

import pytest

from web import create_app


@pytest.fixture
def entry_client(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True
    client = app.test_client()
    password = "sample-for-tests"
    created = client.post(
        "/api/vault/create",
        json={"password": password, "confirm_password": password},
    )
    assert created.status_code == 201
    headers = {"X-CSRF-Token": created.get_json()["csrf_token"]}
    manager = app.extensions["vault_manager"]
    entry = manager.add_password(
        title="One",
        website="https://example.org",
        username="demo",
        password="dummy",
        notes="keep me",
        favorite=True,
    )
    return client, manager, entry, headers


def test_partial_edit_preserves_unspecified_fields_on_disk(entry_client):
    client, manager, entry, headers = entry_client
    before = entry.to_dict()
    result = client.put(
        f"/api/vault/entries/{entry.id}", headers=headers, json={"favorite": False}
    )
    assert result.status_code == 200
    assert "password" not in result.get_json()["entry"]
    manager.lock()
    saved = manager.unlock("sample-for-tests").get_entry(entry.id)
    assert saved.favorite is False
    for key in ("title", "username", "website", "notes", "password", "created_at"):
        assert getattr(saved, key) == before[key]


def test_explicit_empty_notes_clear_only_notes(entry_client):
    client, manager, entry, headers = entry_client
    result = client.put(
        f"/api/vault/entries/{entry.id}",
        headers=headers,
        json={"notes": "", "password": ""},
    )
    assert result.status_code == 200
    saved = manager.vault.get_entry(entry.id)
    assert saved.notes == ""
    assert saved.title == "One"
    assert saved.password == "dummy"


@pytest.mark.parametrize(
    "fields",
    [
        {},
        {"title": 123},
        {"favorite": "false"},
        {"password": True},
        {"notes": []},
    ],
)
def test_invalid_update_does_not_write(entry_client, fields):
    client, manager, entry, headers = entry_client
    before = manager.filename.read_bytes()
    result = client.put(f"/api/vault/entries/{entry.id}", headers=headers, json=fields)
    assert result.status_code == 400
    assert manager.filename.read_bytes() == before


def test_invalid_favorite_does_not_create_entry(entry_client):
    client, manager, _, headers = entry_client
    result = client.post(
        "/api/vault/entries",
        headers=headers,
        json={"password": "dummy", "favorite": "false"},
    )
    assert result.status_code == 400
    assert manager.vault.count() == 1
