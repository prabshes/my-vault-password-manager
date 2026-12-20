"""Only authorised actions should extend the inactivity deadline."""

import pytest

from web import create_app


@pytest.fixture
def active_session(tmp_path, monkeypatch):
    app = create_app(tmp_path / "vault.dat")
    app.config["TESTING"] = True
    client = app.test_client()
    monkeypatch.setattr("web.routes.monotonic", lambda: 100.0)
    response = client.post(
        "/api/vault/create",
        json={"password": "sample-for-tests", "confirm_password": "sample-for-tests"},
    )
    assert response.status_code == 201
    assert app.extensions["last_activity"] == 100.0
    monkeypatch.setattr("web.routes.monotonic", lambda: 150.0)
    return app, client, response.get_json()["csrf_token"]


@pytest.mark.parametrize("path", ["lock", "change-master-password", "entries"])
def test_rejected_csrf_does_not_extend_deadline(active_session, path):
    app, client, _ = active_session
    response = client.post(f"/api/vault/{path}", json={"password": "dummy"})
    assert response.status_code == 403
    assert app.extensions["last_activity"] == 100.0


def test_authorised_write_extends_deadline(active_session):
    app, client, token = active_session
    response = client.post(
        "/api/vault/entries",
        json={"title": "Example", "password": "dummy"},
        headers={"X-CSRF-Token": token},
    )
    assert response.status_code == 201
    assert app.extensions["last_activity"] == 150.0
