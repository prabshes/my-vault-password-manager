from web import create_app


def test_content_security_policy(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    client = app.test_client()

    response = client.get("/")
    csp = response.headers["Content-Security-Policy"]

    assert "default-src 'self'" in csp
    assert "script-src 'self'" in csp
    assert "style-src 'self'" in csp
    assert "connect-src 'self'" in csp
    assert "object-src 'none'" in csp
    assert "frame-ancestors 'none'" in csp
    assert "base-uri 'none'" in csp
    assert "form-action 'self'" in csp

    assert "'unsafe-inline'" not in csp
    assert "'unsafe-eval'" not in csp


def test_browser_security_headers(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    client = app.test_client()

    response = client.get("/")

    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"


def test_permissions_policy(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    client = app.test_client()

    response = client.get("/")
    policy = response.headers["Permissions-Policy"]

    assert "camera=()" in policy
    assert "microphone=()" in policy
    assert "geolocation=()" in policy
    assert "payment=()" in policy


def test_html_response_is_not_cached(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    client = app.test_client()

    response = client.get("/")

    assert response.headers["Cache-Control"] == "no-store"


def test_api_response_is_not_cached(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    client = app.test_client()

    response = client.get("/api/vault/status")

    assert response.status_code == 200
    assert response.headers["Cache-Control"] == "no-store"


def test_error_response_has_security_headers(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    client = app.test_client()

    response = client.get("/nonexistent-page")

    assert response.status_code == 404
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "Content-Security-Policy" in response.headers


def test_static_files_allow_normal_caching(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    client = app.test_client()

    response = client.get("/static/css/style.css")

    assert response.status_code == 200
    assert "no-store" not in response.headers.get("Cache-Control", "")


def test_authentication_error_is_not_cached(tmp_path):
    app = create_app(tmp_path / "vault.dat")
    client = app.test_client()

    response = client.post(
        "/api/vault/unlock",
        json={"password": ""},
    )

    assert response.status_code == 400
    assert response.headers["Cache-Control"] == "no-store"
    assert "Content-Security-Policy" in response.headers
