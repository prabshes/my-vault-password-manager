"""Input contracts for the generator and vault forms."""

import pytest

from core.generator import generate_password
from web import create_app


@pytest.mark.parametrize(
    "url", ["/api/vault/unlock", "/api/vault/create", "/api/password/generate"]
)
def test_reject_non_object_json(tmp_path, url):
    app = create_app(tmp_path / "vault.dat")
    result = app.test_client().post(url, json=["unexpected"])
    assert result.status_code == 400
    assert result.get_json()["success"] is False


@pytest.mark.parametrize(
    "payload",
    [
        {"length": 20.5},
        {"length": "20"},
        {"length": 1025},
        {"include_symbols": "false"},
    ],
)
def test_reject_invalid_generator_settings(tmp_path, payload):
    result = (
        create_app(tmp_path / "vault.dat")
        .test_client()
        .post("/api/password/generate", json=payload)
    )
    assert result.status_code == 400
    assert "password" not in result.get_json()


def test_generator_upper_boundary():
    assert len(generate_password(1024)) == 1024
    with pytest.raises(ValueError):
        generate_password(1025)
