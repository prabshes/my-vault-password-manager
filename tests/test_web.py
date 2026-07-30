from web import create_app


def test_homepage_loads_successfully():
    app = create_app()
    app.config["TESTING"] = True

    client = app.test_client()
    response = client.get("/")

    assert response.status_code == 200
    assert b"My Vault Password Manager" in response.data
