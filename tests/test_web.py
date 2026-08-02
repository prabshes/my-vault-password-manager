from web import create_app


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
