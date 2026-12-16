from pathlib import Path
from threading import RLock
from flask import Flask, request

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

    @app.after_request
    def apply_security_headers(response):
        """Apply browser security and caching protections."""

        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "img-src 'self' data:; "
            "font-src 'self'; "
            "connect-src 'self'; "
            "object-src 'none'; "
            "frame-src 'none'; "
            "frame-ancestors 'none'; "
            "base-uri 'none'; "
            "form-action 'self'"
        )

        response.headers["X-Content-Type-Options"] = "nosniff"

        response.headers["X-Frame-Options"] = "DENY"

        response.headers["Referrer-Policy"] = "no-referrer"

        response.headers["Permissions-Policy"] = (
            "camera=(), " "microphone=(), " "geolocation=(), " "payment=()"
        )

        if request.endpoint != "static":
            response.headers["Cache-Control"] = "no-store"

        return response

    return app
