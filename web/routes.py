from flask import Blueprint, current_app, jsonify, render_template

web_blueprint = Blueprint("web", __name__)


@web_blueprint.get("/")
def index():
    """Display the initial My Vault web page."""

    return render_template("index.html")


@web_blueprint.get("/api/vault/status")
def vault_status():
    """Return basic vault status without exposing vault data."""

    vault_manager = current_app.extensions["vault_manager"]

    return jsonify(
        {
            "vault_exists": vault_manager.vault_exists(),
            "is_unlocked": vault_manager.is_unlocked,
        }
    )
