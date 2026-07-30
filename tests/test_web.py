from web import create_app


def test_homepage_loads_successfully(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True

    client = app.test_client()
    response = client.get("/")

    assert response.status_code == 200
    assert b"My Vault Password Manager" in response.data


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
