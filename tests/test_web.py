from web import create_app


def unlock_client(client, master_password):
    """Unlock the vault and return the CSRF token."""

    response = client.post(
        "/api/vault/unlock",
        json={"password": master_password},
    )

    assert response.status_code == 200

    data = response.get_json()

    return data["csrf_token"]


def test_homepage_loads_successfully(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    client = app.test_client()
    response = client.get("/")

    assert response.status_code == 200
    assert b"<h1>My Vault</h1>" in response.data


def test_vault_status_endpoint_returns_json(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    client = app.test_client()
    response = client.get("/api/vault/status")

    assert response.status_code == 200
    assert response.is_json is True

    data = response.get_json()

    assert data["vault_exists"] is False
    assert data["is_unlocked"] is False


def test_unlock_endpoint_unlocks_vault_with_correct_password(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)
    vault_manager.lock()

    client = app.test_client()

    response = client.post(
        "/api/vault/unlock",
        json={"password": master_password},
    )

    assert response.status_code == 200
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is True
    assert data["is_unlocked"] is True
    assert vault_manager.is_unlocked is True


def test_unlock_endpoint_rejects_incorrect_password(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)
    vault_manager.lock()

    client = app.test_client()

    response = client.post(
        "/api/vault/unlock",
        json={"password": "wrong-password-test"},
    )

    assert response.status_code == 401

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "Incorrect master password or corrupted vault."
    assert vault_manager.is_unlocked is False


def test_unlock_endpoint_requires_password(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    client = app.test_client()

    response = client.post(
        "/api/vault/unlock",
        json={},
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "Master password is required."


def test_entries_endpoint_rejects_access_while_vault_is_locked(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)
    vault_manager.lock()

    client = app.test_client()
    response = client.get("/api/vault/entries")

    assert response.status_code == 423
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "The vault is locked."


def test_entries_endpoint_rejects_unauthenticated_browser_session(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    client = app.test_client()
    response = client.get("/api/vault/entries")

    assert response.status_code == 423
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "The vault session is locked."


def test_second_browser_unlock_invalidates_first_browser_session(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)
    vault_manager.lock()

    client_a = app.test_client()
    client_b = app.test_client()

    # Browser A unlocks first.
    response_a = client_a.post(
        "/api/vault/unlock",
        json={"password": master_password},
    )

    assert response_a.status_code == 200

    # Browser A can access the vault.
    entries_a = client_a.get("/api/vault/entries")
    assert entries_a.status_code == 200

    # Browser B unlocks and becomes the active session.
    response_b = client_b.post(
        "/api/vault/unlock",
        json={"password": master_password},
    )

    assert response_b.status_code == 200

    # Browser B can access the vault.
    entries_b = client_b.get("/api/vault/entries")
    assert entries_b.status_code == 200

    # Browser A should now be rejected.
    old_session_response = client_a.get("/api/vault/entries")

    assert old_session_response.status_code == 423
    assert old_session_response.is_json is True

    data = old_session_response.get_json()

    assert data["success"] is False
    assert data["error"] == "The vault session is locked."


def test_create_entry_endpoint_rejects_missing_csrf_token(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    client = app.test_client()

    unlock_client(client, master_password)

    response = client.post(
        "/api/vault/entries",
        json={
            "title": "Example",
            "website": "https://example.com",
            "username": "test-user",
            "password": "test-password",
            "notes": "",
            "favorite": False,
        },
    )

    assert response.status_code == 403

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "Invalid CSRF token."
    assert vault_manager.list_passwords() == []


def test_create_entry_endpoint_rejects_invalid_csrf_token(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    client = app.test_client()

    unlock_client(client, master_password)

    response = client.post(
        "/api/vault/entries",
        json={
            "title": "Example",
            "website": "https://example.com",
            "username": "test-user",
            "password": "test-password",
            "notes": "",
            "favorite": False,
        },
        headers={
            "X-CSRF-Token": "wrong-token",
        },
    )

    assert response.status_code == 403

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "Invalid CSRF token."
    assert vault_manager.list_passwords() == []


def test_entries_endpoint_returns_password_metadata_when_unlocked(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    favorite_entry = vault_manager.add_password(
        title="GitHub",
        website="https://github.com",
        username="test-user",
        password="github-secret-test",
        notes="Development account",
        favorite=True,
    )

    normal_entry = vault_manager.add_password(
        title="Email",
        website="https://mail.example.com",
        username="test@example.com",
        password="email-secret-test",
        notes="Test email account",
        favorite=False,
    )

    client = app.test_client()

    unlock_response = client.post(
        "/api/vault/unlock",
        json={"password": master_password},
    )

    assert unlock_response.status_code == 200

    response = client.get("/api/vault/entries")

    assert response.status_code == 200
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is True
    assert data["count"] == 2
    assert len(data["entries"]) == 2

    # Favourite entries should appear first.
    assert data["entries"][0]["id"] == favorite_entry.id
    assert data["entries"][1]["id"] == normal_entry.id

    assert data["entries"][0] == {
        "id": favorite_entry.id,
        "title": "GitHub",
        "website": "https://github.com",
        "username": "test-user",
        "notes": "Development account",
        "favorite": True,
        "created_at": favorite_entry.created_at,
        "updated_at": favorite_entry.updated_at,
    }

    # Password values must never appear in the list response.
    assert "password" not in data["entries"][0]
    assert "password" not in data["entries"][1]
    assert b"github-secret-test" not in response.data
    assert b"email-secret-test" not in response.data


def test_lock_endpoint_locks_unlocked_vault(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)
    vault_manager.lock()

    client = app.test_client()

    csrf_token = unlock_client(client, master_password)

    assert vault_manager.is_unlocked is True

    response = client.post(
        "/api/vault/lock",
        headers={
            "X-CSRF-Token": csrf_token,
        },
    )

    assert response.status_code == 200
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is True
    assert data["is_unlocked"] is False
    assert vault_manager.is_unlocked is False


def test_create_entry_endpoint_adds_password_when_unlocked(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    client = app.test_client()

    csrf_token = unlock_client(client, master_password)

    response = client.post(
        "/api/vault/entries",
        json={
            "title": "Example",
            "website": "https://example.com",
            "username": "test-user",
            "password": "test-secret-password",
            "notes": "Test entry",
            "favorite": False,
        },
        headers={
            "X-CSRF-Token": csrf_token,
        },
    )

    assert response.status_code == 201
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is True
    assert data["entry"]["title"] == "Example"
    assert data["entry"]["website"] == "https://example.com"
    assert data["entry"]["username"] == "test-user"
    assert data["entry"]["notes"] == "Test entry"
    assert data["entry"]["favorite"] is False

    assert "password" not in data["entry"]

    entries = vault_manager.list_passwords()
    assert len(entries) == 1
    assert entries[0].password == "test-secret-password"


def test_create_entry_endpoint_rejects_access_while_vault_is_locked(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)
    vault_manager.lock()

    client = app.test_client()

    response = client.post(
        "/api/vault/entries",
        json={
            "title": "Example",
            "website": "https://example.com",
            "username": "test-user",
            "password": "test-secret-password",
        },
    )

    assert response.status_code == 423
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "The vault is locked."


def test_password_endpoint_returns_password_for_unlocked_entry(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    entry = vault_manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="test-secret-password",
        notes="Test entry",
        favorite=False,
    )

    client = app.test_client()

    unlock_response = client.post(
        "/api/vault/unlock",
        json={"password": master_password},
    )

    assert unlock_response.status_code == 200

    response = client.get(f"/api/vault/entries/{entry.id}/password")

    assert response.status_code == 200
    assert response.is_json is True
    assert response.headers["Cache-Control"] == "no-store"

    data = response.get_json()

    assert data["success"] is True
    assert data["password"] == "test-secret-password"


def test_password_endpoint_rejects_access_while_vault_is_locked(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    entry = vault_manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="test-secret-password",
    )

    vault_manager.lock()

    client = app.test_client()

    response = client.get(f"/api/vault/entries/{entry.id}/password")

    assert response.status_code == 423
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "The vault is locked."


def test_password_endpoint_returns_404_for_unknown_entry(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    client = app.test_client()

    unlock_response = client.post(
        "/api/vault/unlock",
        json={"password": master_password},
    )

    assert unlock_response.status_code == 200

    response = client.get("/api/vault/entries/not-a-real-entry/password")

    assert response.status_code == 404
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "Password entry not found."


def test_update_entry_endpoint_updates_password_entry_when_unlocked(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    entry = vault_manager.add_password(
        title="Old Title",
        website="https://old.example.com",
        username="old-user",
        password="old-password",
        notes="Old notes",
        favorite=False,
    )

    client = app.test_client()

    csrf_token = unlock_client(client, master_password)

    response = client.put(
        f"/api/vault/entries/{entry.id}",
        json={
            "title": "New Title",
            "website": "https://new.example.com",
            "username": "new-user",
            "password": "new-password",
            "notes": "New notes",
            "favorite": True,
        },
        headers={
            "X-CSRF-Token": csrf_token,
        },
    )

    assert response.status_code == 200
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is True
    assert data["entry"]["title"] == "New Title"
    assert data["entry"]["website"] == "https://new.example.com"
    assert data["entry"]["username"] == "new-user"
    assert data["entry"]["notes"] == "New notes"
    assert data["entry"]["favorite"] is True
    assert "password" not in data["entry"]

    updated_entry = vault_manager.vault.get_entry(entry.id)

    assert updated_entry.password == "new-password"


def test_update_entry_endpoint_rejects_access_while_vault_is_locked(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    entry = vault_manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="test-password",
    )

    vault_manager.lock()

    client = app.test_client()

    response = client.put(
        f"/api/vault/entries/{entry.id}",
        json={
            "title": "Updated",
            "website": "https://example.com",
            "username": "test-user",
            "password": "new-password",
            "notes": "",
            "favorite": False,
        },
    )

    assert response.status_code == 423

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "The vault is locked."


def test_update_entry_endpoint_returns_404_for_unknown_entry(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    client = app.test_client()

    csrf_token = unlock_client(client, master_password)

    response = client.put(
        "/api/vault/entries/not-a-real-entry",
        json={
            "title": "Updated",
            "website": "https://example.com",
            "username": "test-user",
            "password": "new-password",
            "notes": "",
            "favorite": False,
        },
        headers={
            "X-CSRF-Token": csrf_token,
        },
    )

    assert response.status_code == 404

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "Password entry not found."


def test_delete_entry_endpoint_deletes_password_entry_when_unlocked(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    entry = vault_manager.add_password(
        title="Delete Me",
        website="https://example.com",
        username="test-user",
        password="test-password",
    )

    client = app.test_client()

    csrf_token = unlock_client(client, master_password)

    response = client.delete(
        f"/api/vault/entries/{entry.id}",
        headers={
            "X-CSRF-Token": csrf_token,
        },
    )

    assert response.status_code == 200
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is True
    assert vault_manager.list_passwords() == []


def test_delete_entry_endpoint_rejects_access_while_vault_is_locked(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    entry = vault_manager.add_password(
        title="Delete Me",
        website="https://example.com",
        username="test-user",
        password="test-password",
    )

    vault_manager.lock()

    client = app.test_client()

    response = client.delete(f"/api/vault/entries/{entry.id}")

    assert response.status_code == 423
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "The vault is locked."


def test_delete_entry_endpoint_returns_404_for_unknown_entry(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    client = app.test_client()

    csrf_token = unlock_client(client, master_password)

    response = client.delete(
        "/api/vault/entries/not-a-real-entry",
        headers={
            "X-CSRF-Token": csrf_token,
        },
    )

    assert response.status_code == 404
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "Password entry not found."


def test_create_vault_endpoint_creates_new_vault(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    client = app.test_client()

    response = client.post(
        "/api/vault/create",
        json={
            "password": master_password,
            "confirm_password": master_password,
        },
    )

    assert response.status_code == 201
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is True
    assert data["is_unlocked"] is True

    vault_manager = app.extensions["vault_manager"]

    assert vault_manager.vault_exists() is True
    assert vault_manager.is_unlocked is True


def test_create_vault_endpoint_rejects_mismatched_passwords(tmp_path):
    vault_path = tmp_path / "vault.dat"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    client = app.test_client()

    response = client.post(
        "/api/vault/create",
        json={
            "password": "correct-horse-test",
            "confirm_password": "different-password",
        },
    )

    assert response.status_code == 400
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "Master passwords do not match."


def test_create_vault_endpoint_prevents_overwriting_existing_vault(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    client = app.test_client()

    response = client.post(
        "/api/vault/create",
        json={
            "password": "another-password-test",
            "confirm_password": "another-password-test",
        },
    )

    assert response.status_code == 409
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "A vault already exists."


def test_generate_password_endpoint_returns_generated_password(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    client = app.test_client()

    response = client.post(
        "/api/password/generate",
        json={
            "length": 20,
            "include_symbols": True,
        },
    )

    assert response.status_code == 200
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is True
    assert isinstance(data["password"], str)
    assert len(data["password"]) == 20


def test_generate_password_endpoint_rejects_invalid_length(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    client = app.test_client()

    response = client.post(
        "/api/password/generate",
        json={
            "length": 4,
            "include_symbols": True,
        },
    )

    assert response.status_code == 400
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is False


def test_vault_session_expires_after_inactivity(tmp_path, monkeypatch):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)
    vault_manager.lock()

    client = app.test_client()

    current_time = 1_000_000.0

    monkeypatch.setattr(
        "web.routes.monotonic",
        lambda: current_time,
    )

    unlock_response = client.post(
        "/api/vault/unlock",
        json={"password": master_password},
    )

    assert unlock_response.status_code == 200
    assert vault_manager.is_unlocked is True

    current_time += 601

    status_response = client.get("/api/vault/status")

    assert status_response.status_code == 200

    data = status_response.get_json()

    assert data["is_unlocked"] is False
    assert vault_manager.is_unlocked is False


def test_update_entry_endpoint_keeps_existing_password_when_password_is_blank(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    entry = vault_manager.add_password(
        title="Example",
        website="https://example.com",
        username="test-user",
        password="original-password",
        notes="Old notes",
        favorite=False,
    )

    client = app.test_client()

    csrf_token = unlock_client(client, master_password)

    response = client.put(
        f"/api/vault/entries/{entry.id}",
        json={
            "title": "Updated Example",
            "website": "https://example.com",
            "username": "test-user",
            "password": "",
            "notes": "Updated notes",
            "favorite": True,
        },
        headers={
            "X-CSRF-Token": csrf_token,
        },
    )

    assert response.status_code == 200
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is True
    assert data["entry"]["title"] == "Updated Example"
    assert data["entry"]["notes"] == "Updated notes"
    assert data["entry"]["favorite"] is True

    updated_entry = vault_manager.vault.get_entry(entry.id)

    assert updated_entry.password == "original-password"


def test_lock_endpoint_rejects_unauthenticated_browser_session(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    client = app.test_client()

    response = client.post("/api/vault/lock")

    assert response.status_code == 423
    assert response.is_json is True

    data = response.get_json()

    assert data["success"] is False
    assert data["error"] == "The vault session is locked."
    assert vault_manager.is_unlocked is True


def test_vault_timeout_without_session_cookie(tmp_path, monkeypatch):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    current_time = 1_000_000.0

    monkeypatch.setattr(
        "web.routes.monotonic",
        lambda: current_time,
    )

    client_a = app.test_client()
    client_b = app.test_client()

    unlock_client(client_a, master_password)

    assert vault_manager.is_unlocked is True

    # Simulate more than 10 minutes of inactivity.
    current_time += 601

    # Client B has no authenticated session cookie.
    response = client_b.get("/api/vault/status")

    assert response.status_code == 200
    assert response.get_json()["is_unlocked"] is False

    assert vault_manager.is_unlocked is False
    assert app.extensions["active_session_id"] is None
    assert app.extensions["last_activity"] is None


def test_stale_session_cannot_extend_active_session(tmp_path, monkeypatch):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    current_time = 1_000_000.0

    monkeypatch.setattr(
        "web.routes.monotonic",
        lambda: current_time,
    )

    client_a = app.test_client()
    client_b = app.test_client()

    unlock_client(client_a, master_password)

    current_time += 10

    unlock_client(client_b, master_password)

    active_session_id = app.extensions["active_session_id"]
    last_activity = app.extensions["last_activity"]

    current_time += 100

    # Browser A is no longer the active session.
    response = client_a.get("/api/vault/entries")

    assert response.status_code == 423
    assert vault_manager.is_unlocked is True

    assert app.extensions["active_session_id"] == active_session_id
    assert app.extensions["last_activity"] == last_activity


def test_stale_session_cannot_lock_active_vault(tmp_path):
    vault_path = tmp_path / "vault.dat"
    master_password = "correct-horse-test"

    app = create_app(vault_path)
    app.config["TESTING"] = True

    vault_manager = app.extensions["vault_manager"]
    vault_manager.create_vault(master_password)

    client_a = app.test_client()
    client_b = app.test_client()

    csrf_token_a = unlock_client(client_a, master_password)

    csrf_token_b = unlock_client(client_b, master_password)

    active_session_id = app.extensions["active_session_id"]
    last_activity = app.extensions["last_activity"]

    # Browser A attempts to lock the vault.
    response = client_a.post(
        "/api/vault/lock",
        headers={
            "X-CSRF-Token": csrf_token_a,
        },
    )

    assert response.status_code == 423

    # Browser B must remain authenticated.
    assert vault_manager.is_unlocked is True
    assert app.extensions["active_session_id"] == active_session_id
    assert app.extensions["last_activity"] == last_activity

    response = client_b.get("/api/vault/entries")

    assert response.status_code == 200

    # The active browser can still lock the vault.
    response = client_b.post(
        "/api/vault/lock",
        headers={
            "X-CSRF-Token": csrf_token_b,
        },
    )

    assert response.status_code == 200
    assert vault_manager.is_unlocked is False
    assert app.extensions["active_session_id"] is None
    assert app.extensions["last_activity"] is None


def test_status_does_not_refresh_activity(tmp_path, monkeypatch):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    manager = app.extensions["vault_manager"]
    manager.create_vault("correct-horse-test")

    current_time = 1_000_000.0

    monkeypatch.setattr(
        "web.routes.monotonic",
        lambda: current_time,
    )

    client = app.test_client()

    unlock_client(client, "correct-horse-test")

    last_activity = app.extensions["last_activity"]

    current_time += 300

    response = client.get("/api/vault/status")

    assert response.status_code == 200
    assert response.get_json()["is_unlocked"] is True

    assert app.extensions["last_activity"] == last_activity

    current_time += 300

    response = client.get("/api/vault/status")

    assert response.status_code == 200
    assert response.get_json()["is_unlocked"] is False
    assert not manager.is_unlocked


def test_change_master_password_requires_authentication(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    client = app.test_client()

    response = client.post(
        "/api/vault/change-master-password",
        json={
            "current_password": "original-master-password",
            "new_password": "replacement-master-password",
            "confirm_password": "replacement-master-password",
        },
    )

    assert response.status_code == 423


def test_change_master_password_requires_csrf(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    manager = app.extensions["vault_manager"]
    manager.create_vault("original-master-password")

    client = app.test_client()
    unlock_client(client, "original-master-password")

    response = client.post(
        "/api/vault/change-master-password",
        json={
            "current_password": "original-master-password",
            "new_password": "replacement-master-password",
            "confirm_password": "replacement-master-password",
        },
    )

    assert response.status_code == 403
    assert manager.verify_master_password("original-master-password")


def test_change_master_password_rejects_wrong_password(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    manager = app.extensions["vault_manager"]
    manager.create_vault("original-master-password")

    client = app.test_client()

    csrf_token = unlock_client(client, "original-master-password")

    response = client.post(
        "/api/vault/change-master-password",
        headers={"X-CSRF-Token": csrf_token},
        json={
            "current_password": "incorrect-master-password",
            "new_password": "replacement-master-password",
            "confirm_password": "replacement-master-password",
        },
    )

    assert response.status_code == 403
    assert manager.verify_master_password("original-master-password")
    assert manager.is_unlocked


def test_change_master_password_rejects_mismatch(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    manager = app.extensions["vault_manager"]
    manager.create_vault("original-master-password")

    client = app.test_client()

    csrf_token = unlock_client(client, "original-master-password")

    response = client.post(
        "/api/vault/change-master-password",
        headers={"X-CSRF-Token": csrf_token},
        json={
            "current_password": "original-master-password",
            "new_password": "replacement-master-password",
            "confirm_password": "different-master-password",
        },
    )

    assert response.status_code == 400
    assert manager.verify_master_password("original-master-password")


def test_change_master_password_success(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    old_password = "original-master-password"
    new_password = "replacement-master-password"

    manager = app.extensions["vault_manager"]
    manager.create_vault(old_password)

    manager.add_password(
        title="Test Account",
        website="https://example.com",
        username="test-user",
        password="dummy-entry-password",
        notes="Test entry",
        favorite=True,
    )

    client = app.test_client()
    csrf_token = unlock_client(client, old_password)

    response = client.post(
        "/api/vault/change-master-password",
        headers={"X-CSRF-Token": csrf_token},
        json={
            "current_password": old_password,
            "new_password": new_password,
            "confirm_password": new_password,
        },
    )

    assert response.status_code == 200
    assert response.get_json()["success"] is True

    assert not manager.is_unlocked
    assert app.extensions["active_session_id"] is None
    assert app.extensions["last_activity"] is None

    # The previous session must no longer have access.
    response = client.get("/api/vault/entries")

    assert response.status_code == 423

    # The old master password must be rejected.
    response = client.post(
        "/api/vault/unlock",
        json={"password": old_password},
    )

    assert response.status_code != 200

    # The new master password must work.
    unlock_client(client, new_password)

    assert manager.is_unlocked

    entries = manager.list_passwords()

    assert len(entries) == 1
    assert entries[0].title == "Test Account"
    assert entries[0].username == "test-user"
    assert entries[0].password == "dummy-entry-password"
    assert entries[0].favorite is True


def test_change_master_password_handles_save_failure(tmp_path, monkeypatch):
    vault_path = tmp_path / "vault.dat"
    app = create_app(vault_path)
    app.config["TESTING"] = True

    old_password = "original-master-password"
    new_password = "replacement-master-password"

    manager = app.extensions["vault_manager"]
    manager.create_vault(old_password)

    client = app.test_client()
    csrf_token = unlock_client(client, old_password)

    original_file = vault_path.read_bytes()
    original_session_id = app.extensions["active_session_id"]

    def failing_save(*args, **kwargs):
        raise OSError("Simulated disk write failure")

    with monkeypatch.context() as patch:
        patch.setattr(
            "core.manager.save_vault",
            failing_save,
        )

        response = client.post(
            "/api/vault/change-master-password",
            headers={"X-CSRF-Token": csrf_token},
            json={
                "current_password": old_password,
                "new_password": new_password,
                "confirm_password": new_password,
            },
        )

    assert response.status_code == 500
    assert response.get_json()["success"] is False

    assert manager.is_unlocked
    assert manager.verify_master_password(old_password)
    assert not manager.verify_master_password(new_password)

    assert vault_path.read_bytes() == original_file

    assert app.extensions["active_session_id"] == original_session_id

    response = client.get("/api/vault/entries")
    assert response.status_code == 200


def test_unlock_rate_limit(tmp_path, monkeypatch):
    clock = [100.0]

    monkeypatch.setattr(
        "web.rate_limiter.monotonic",
        lambda: clock[0],
    )

    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    manager = app.extensions["vault_manager"]
    manager.create_vault("original-master-password")
    manager.lock()

    client = app.test_client()

    for _ in range(4):
        response = client.post(
            "/api/vault/unlock",
            json={"password": "incorrect-password"},
        )

        assert response.status_code == 401

    response = client.post(
        "/api/vault/unlock",
        json={"password": "incorrect-password"},
    )

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "60"
    assert response.get_json()["retry_after"] == 60

    assert not manager.is_unlocked

    # Even the correct password is blocked.
    response = client.post(
        "/api/vault/unlock",
        json={"password": "original-master-password"},
    )

    assert response.status_code == 429

    # Simulate lockout expiry.
    clock[0] += 60

    unlock_client(client, "original-master-password")

    assert manager.is_unlocked


def test_successful_unlock_resets_rate_limiter(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    manager = app.extensions["vault_manager"]
    manager.create_vault("original-master-password")
    manager.lock()

    client = app.test_client()
    limiter = app.extensions["authentication_limiter"]

    for _ in range(3):
        response = client.post(
            "/api/vault/unlock",
            json={"password": "incorrect-password"},
        )

        assert response.status_code == 401

    assert limiter.failed_attempts == 3

    unlock_client(client, "original-master-password")

    assert limiter.failed_attempts == 0
    assert limiter.retry_after() == 0


def test_rate_limit_is_shared_between_clients(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "web.rate_limiter.monotonic",
        lambda: 100.0,
    )

    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    manager = app.extensions["vault_manager"]
    manager.create_vault("original-master-password")
    manager.lock()

    client_one = app.test_client()
    client_two = app.test_client()

    for _ in range(4):
        response = client_one.post(
            "/api/vault/unlock",
            json={"password": "incorrect-password"},
        )

        assert response.status_code == 401

    response = client_two.post(
        "/api/vault/unlock",
        json={"password": "incorrect-password"},
    )

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "60"


def test_change_master_password_shares_rate_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "web.rate_limiter.monotonic",
        lambda: 100.0,
    )

    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    manager = app.extensions["vault_manager"]
    manager.create_vault("original-master-password")

    client = app.test_client()

    csrf_token = unlock_client(client, "original-master-password")

    other_client = app.test_client()

    for _ in range(4):
        response = other_client.post(
            "/api/vault/unlock",
            json={"password": "incorrect-password"},
        )

        assert response.status_code == 401

    response = client.post(
        "/api/vault/change-master-password",
        headers={"X-CSRF-Token": csrf_token},
        json={
            "current_password": "incorrect-password",
            "new_password": "replacement-master-password",
            "confirm_password": "replacement-master-password",
        },
    )

    assert response.status_code == 429
    assert response.headers["Retry-After"] == "60"

    assert manager.verify_master_password("original-master-password")

    response = other_client.post(
        "/api/vault/unlock",
        json={"password": "original-master-password"},
    )

    assert response.status_code == 429
