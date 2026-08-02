from flask import (
    Blueprint,
    current_app,
    jsonify,
    render_template,
    request,
)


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


@web_blueprint.post("/api/vault/unlock")
def unlock_vault():
    """Unlock the encrypted vault using a submitted master password."""

    request_data = request.get_json(silent=True) or {}
    password = request_data.get("password")

    if not isinstance(password, str) or not password:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Master password is required.",
                }
            ),
            400,
        )

    vault_manager = current_app.extensions["vault_manager"]

    try:
        vault_manager.unlock(password)
    except FileNotFoundError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Vault file was not found.",
                }
            ),
            404,
        )
    except ValueError as error:
        return (
            jsonify(
                {
                    "success": False,
                    "error": str(error),
                }
            ),
            401,
        )

    return jsonify(
        {
            "success": True,
            "is_unlocked": vault_manager.is_unlocked,
        }
    )
