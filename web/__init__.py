from pathlib import Path
from threading import RLock
from flask import Flask

from core.constants import DEFAULT_VAULT_PATH
from core.manager import VaultManager


import secrets
from datetime import timedelta
from web.rate_limiter import AuthenticationRateLimiter


def create_app(vault_path: str | Path = DEFAULT_VAULT_PATH) -> Flask:
    """Create and configure the My Vault web application."""

    app = Flask(__name__)

    app.config.update(
        SECRET_KEY=secrets.token_hex(32),
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
        SESSION_COOKIE_NAME="my_vault_session",
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=10),
    )

    app.extensions["vault_manager"] = VaultManager(vault_path)
    app.extensions["active_session_id"] = None
    app.extensions["last_activity"] = None
    app.extensions["vault_lock"] = RLock()
    app.extensions["authentication_limiter"] = AuthenticationRateLimiter(
        max_attempts=5,
        lockout_seconds=60,
    )

    from web.routes import web_blueprint

    app.register_blueprint(web_blueprint)

    return app
