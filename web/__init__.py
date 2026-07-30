from pathlib import Path

from flask import Flask

from core.constants import DEFAULT_VAULT_PATH
from core.manager import VaultManager


def create_app(vault_path: str | Path = DEFAULT_VAULT_PATH) -> Flask:
    """Create and configure the My Vault web application."""

    app = Flask(__name__)

    app.extensions["vault_manager"] = VaultManager(vault_path)

    from web.routes import web_blueprint

    app.register_blueprint(web_blueprint)

    return app
