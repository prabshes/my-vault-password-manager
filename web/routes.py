from flask import (
    Blueprint,
    current_app,
    g,
    jsonify,
    render_template,
    request,
    session,
)

import secrets
from time import monotonic
from core.exceptions import EntryNotFoundError, VaultLockedError

web_blueprint = Blueprint("web", __name__)


SESSION_TIMEOUT_SECONDS = 10 * 60  # 10 minutes


def _authentication_rate_limit_response():
    """Return HTTP 429 when authentication is temporarily blocked."""

    limiter = current_app.extensions["authentication_limiter"]

    retry_after = limiter.retry_after()

    if retry_after == 0:
        return None

    response = jsonify(
        {
            "success": False,
            "error": (
                "Too many failed authentication attempts. "
                f"Try again in {retry_after} seconds."
            ),
            "retry_after": retry_after,
        }
    )

    response.headers["Retry-After"] = str(retry_after)

    return response, 429


def _start_authenticated_session() -> str:
    """Create a new authenticated browser session and return its CSRF token."""

    session_id = secrets.token_urlsafe(32)
    csrf_token = secrets.token_urlsafe(32)

    session.clear()
    session["authenticated"] = True
    session["session_id"] = session_id
    session["csrf_token"] = csrf_token
    session.permanent = True

    current_app.extensions["active_session_id"] = session_id
    current_app.extensions["last_activity"] = monotonic()

    return csrf_token


def _csrf_token_is_valid() -> bool:
    """Validate the CSRF token sent by the authenticated browser."""

    request_token = request.headers.get("X-CSRF-Token")
    session_token = session.get("csrf_token")

    if not request_token or not session_token:
        return False

    return secrets.compare_digest(request_token, session_token)


def _lock_active_vault() -> None:
    """Lock the vault and clear server-side session state."""

    vault_manager = current_app.extensions["vault_manager"]

    vault_manager.lock()

    current_app.extensions["active_session_id"] = None
    current_app.extensions["last_activity"] = None


def _enforce_session_timeout() -> bool:
    """Lock an expired active session independently of its browser cookie."""

    active_session_id = current_app.extensions.get("active_session_id")

    last_activity = current_app.extensions.get("last_activity")

    if active_session_id is None:
        return False

    if last_activity is None or monotonic() - last_activity >= SESSION_TIMEOUT_SECONDS:
        _lock_active_vault()
        return True

    return False


def _session_is_authenticated(
    refresh_activity: bool = True,
) -> bool:
    """Validate the browser session and enforce inactivity timeout."""

    _enforce_session_timeout()

    if not session.get("authenticated", False):
        return False

    session_id = session.get("session_id")

    active_session_id = current_app.extensions.get("active_session_id")

    if not session_id or session_id != active_session_id:
        session.clear()
        return False

    if refresh_activity:
        current_app.extensions["last_activity"] = monotonic()

    return True


@web_blueprint.before_request
def check_vault_timeout():
    """Synchronize vault requests and enforce inactivity timeout."""

    vault_lock = current_app.extensions["vault_lock"]

    vault_lock.acquire()
    g.vault_lock_acquired = True

    _enforce_session_timeout()


@web_blueprint.teardown_request
def release_vault_lock(error=None):
    """Release the synchronization lock after request processing."""

    if g.pop("vault_lock_acquired", False):
        current_app.extensions["vault_lock"].release()


@web_blueprint.get("/")
def index():
    """Display the initial My Vault web page."""

    return render_template("index.html")


@web_blueprint.get("/api/vault/status")
def vault_status():
    """Return basic vault status without exposing vault data."""

    vault_manager = current_app.extensions["vault_manager"]

    is_authenticated = vault_manager.is_unlocked and _session_is_authenticated(
        refresh_activity=False
    )

    data = {
        "vault_exists": vault_manager.vault_exists(),
        "is_unlocked": is_authenticated,
    }
    if is_authenticated:
        data["csrf_token"] = session.get("csrf_token")

        last_activity = current_app.extensions["last_activity"]

        data["remaining_seconds"] = max(
            0,
            SESSION_TIMEOUT_SECONDS - (monotonic() - last_activity),
        )

    return jsonify(data)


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
    limiter = current_app.extensions["authentication_limiter"]

    rate_limit_response = _authentication_rate_limit_response()

    if rate_limit_response is not None:
        return rate_limit_response

    try:
        vault_manager.unlock(password)

        limiter.reset()

        csrf_token = _start_authenticated_session()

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

        limiter.record_failure()

        rate_limit_response = _authentication_rate_limit_response()

        if rate_limit_response is not None:
            return rate_limit_response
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
            "csrf_token": csrf_token,
        }
    )


@web_blueprint.get("/api/vault/entries")
def list_vault_entries():
    """Return password-entry metadata when the vault is unlocked."""

    vault_manager = current_app.extensions["vault_manager"]

    if not vault_manager.is_unlocked:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault is locked.",
                }
            ),
            423,
        )

    if not _session_is_authenticated():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault session is locked.",
                }
            ),
            423,
        )

    password_entries = vault_manager.list_passwords()

    entries = [
        {
            "id": entry.id,
            "title": entry.title,
            "website": entry.website,
            "username": entry.username,
            "notes": entry.notes,
            "favorite": entry.favorite,
            "created_at": entry.created_at,
            "updated_at": entry.updated_at,
        }
        for entry in password_entries
    ]

    return jsonify(
        {
            "success": True,
            "count": len(entries),
            "entries": entries,
        }
    )


@web_blueprint.post("/api/vault/lock")
def lock_vault():
    """Lock the vault and clear decrypted state."""
    if not _session_is_authenticated():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault session is locked.",
                }
            ),
            423,
        )

    if not _csrf_token_is_valid():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Invalid CSRF token.",
                }
            ),
            403,
        )

    vault_manager = current_app.extensions["vault_manager"]

    _lock_active_vault()

    session.clear()

    return jsonify(
        {
            "success": True,
            "is_unlocked": vault_manager.is_unlocked,
        }
    )


@web_blueprint.post("/api/vault/change-master-password")
def change_master_password():
    """Change the master password and invalidate the active session."""

    vault_manager = current_app.extensions["vault_manager"]

    if not vault_manager.is_unlocked or not _session_is_authenticated():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault session is locked.",
                }
            ),
            423,
        )

    if not _csrf_token_is_valid():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Invalid CSRF token.",
                }
            ),
            403,
        )

    request_data = request.get_json(silent=True)

    if not isinstance(request_data, dict):
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Invalid request data.",
                }
            ),
            400,
        )

    current_password = request_data.get("current_password")
    new_password = request_data.get("new_password")
    confirm_password = request_data.get("confirm_password")

    if not all(
        isinstance(value, str) and value
        for value in (
            current_password,
            new_password,
            confirm_password,
        )
    ):
        return (
            jsonify(
                {
                    "success": False,
                    "error": "All password fields are required.",
                }
            ),
            400,
        )

    if new_password != confirm_password:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "New passwords do not match.",
                }
            ),
            400,
        )

    if current_password == new_password:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Choose a different master password.",
                }
            ),
            400,
        )

    limiter = current_app.extensions["authentication_limiter"]

    rate_limit_response = _authentication_rate_limit_response()

    if rate_limit_response is not None:
        return rate_limit_response

    try:
        if not vault_manager.verify_master_password(current_password):
            limiter.record_failure()

            rate_limit_response = _authentication_rate_limit_response()

            if rate_limit_response is not None:
                return rate_limit_response
            return (
                jsonify(
                    {
                        "success": False,
                        "error": "Current master password is incorrect.",
                    }
                ),
                403,
            )

        limiter.reset()

        vault_manager.change_master_password(new_password)

    except ValueError as error:
        return (
            jsonify(
                {
                    "success": False,
                    "error": str(error),
                }
            ),
            400,
        )

    except Exception:
        current_app.logger.error("Master password change failed.")

        return (
            jsonify(
                {
                    "success": False,
                    "error": "Unable to change master password.",
                }
            ),
            500,
        )

    _lock_active_vault()
    session.clear()

    return jsonify(
        {
            "success": True,
            "is_unlocked": False,
            "message": "Master password changed successfully.",
        }
    )


@web_blueprint.post("/api/vault/entries")
def create_vault_entry():
    """Create a new password entry when the vault is unlocked."""

    request_data = request.get_json(silent=True) or {}

    title = request_data.get("title", "")
    website = request_data.get("website", "")
    username = request_data.get("username", "")
    password = request_data.get("password")
    notes = request_data.get("notes", "")
    favorite = request_data.get("favorite", False)

    if not isinstance(password, str) or not password:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Password is required.",
                }
            ),
            400,
        )

    vault_manager = current_app.extensions["vault_manager"]

    if not vault_manager.is_unlocked:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault is locked.",
                }
            ),
            423,
        )

    if not _session_is_authenticated():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault session is locked.",
                }
            ),
            423,
        )

    if not _csrf_token_is_valid():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Invalid CSRF token.",
                }
            ),
            403,
        )

    entry = vault_manager.add_password(
        title=title,
        website=website,
        username=username,
        password=password,
        notes=notes,
        favorite=bool(favorite),
    )

    return (
        jsonify(
            {
                "success": True,
                "entry": {
                    "id": entry.id,
                    "title": entry.title,
                    "website": entry.website,
                    "username": entry.username,
                    "notes": entry.notes,
                    "favorite": entry.favorite,
                    "created_at": entry.created_at,
                    "updated_at": entry.updated_at,
                },
            }
        ),
        201,
    )


@web_blueprint.get("/api/vault/entries/<entry_id>/password")
def get_entry_password(entry_id):
    """Return the password for one entry when the vault is unlocked."""

    vault_manager = current_app.extensions["vault_manager"]

    if not vault_manager.is_unlocked:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault is locked.",
                }
            ),
            423,
        )

    if not _session_is_authenticated():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault session is locked.",
                }
            ),
            423,
        )

    try:
        entry = vault_manager.vault.get_entry(entry_id)

    except EntryNotFoundError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Password entry not found.",
                }
            ),
            404,
        )

    response = jsonify(
        {
            "success": True,
            "password": entry.password,
        }
    )

    response.headers["Cache-Control"] = "no-store"

    return response


@web_blueprint.put("/api/vault/entries/<entry_id>")
def update_vault_entry(entry_id):
    """Update an existing password entry when the vault is unlocked."""

    request_data = request.get_json(silent=True) or {}

    title = request_data.get("title", "")
    website = request_data.get("website", "")
    username = request_data.get("username", "")
    password = request_data.get("password")
    notes = request_data.get("notes", "")
    favorite = request_data.get("favorite", False)

    vault_manager = current_app.extensions["vault_manager"]

    if not vault_manager.is_unlocked:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault is locked.",
                }
            ),
            423,
        )

    if not _session_is_authenticated():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault session is locked.",
                }
            ),
            423,
        )

    if not _csrf_token_is_valid():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Invalid CSRF token.",
                }
            ),
            403,
        )

    try:
        existing_entry = vault_manager.vault.get_entry(entry_id)
    except VaultLockedError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault is locked.",
                }
            ),
            423,
        )
    except EntryNotFoundError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Password entry not found.",
                }
            ),
            404,
        )

    if not isinstance(password, str) or not password:
        password = existing_entry.password

    try:
        entry = vault_manager.update_password(
            entry_id,
            title=title,
            website=website,
            username=username,
            password=password,
            notes=notes,
            favorite=bool(favorite),
        )
    except VaultLockedError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault is locked.",
                }
            ),
            423,
        )
    except EntryNotFoundError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Password entry not found.",
                }
            ),
            404,
        )

    return jsonify(
        {
            "success": True,
            "entry": {
                "id": entry.id,
                "title": entry.title,
                "website": entry.website,
                "username": entry.username,
                "notes": entry.notes,
                "favorite": entry.favorite,
                "created_at": entry.created_at,
                "updated_at": entry.updated_at,
            },
        }
    )


@web_blueprint.delete("/api/vault/entries/<entry_id>")
def delete_vault_entry(entry_id):
    """Delete a password entry when the vault is unlocked."""

    vault_manager = current_app.extensions["vault_manager"]

    if not vault_manager.is_unlocked:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault is locked.",
                }
            ),
            423,
        )

    if not _session_is_authenticated():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault session is locked.",
                }
            ),
            423,
        )

    if not _csrf_token_is_valid():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Invalid CSRF token.",
                }
            ),
            403,
        )

    try:
        vault_manager.delete_password(entry_id)
    except VaultLockedError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "The vault is locked.",
                }
            ),
            423,
        )
    except EntryNotFoundError:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Password entry not found.",
                }
            ),
            404,
        )

    return jsonify(
        {
            "success": True,
        }
    )


@web_blueprint.post("/api/vault/create")
def create_vault():
    """Create a new encrypted vault using a master password."""

    request_data = request.get_json(silent=True) or {}

    password = request_data.get("password")
    confirm_password = request_data.get("confirm_password")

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

    if password != confirm_password:
        return (
            jsonify(
                {
                    "success": False,
                    "error": "Master passwords do not match.",
                }
            ),
            400,
        )

    vault_manager = current_app.extensions["vault_manager"]

    if vault_manager.vault_exists():
        return (
            jsonify(
                {
                    "success": False,
                    "error": "A vault already exists.",
                }
            ),
            409,
        )

    try:
        vault_manager.create_vault(password)

        csrf_token = _start_authenticated_session()

    except ValueError as error:
        return (
            jsonify(
                {
                    "success": False,
                    "error": str(error),
                }
            ),
            400,
        )

    return (
        jsonify(
            {
                "success": True,
                "is_unlocked": vault_manager.is_unlocked,
                "csrf_token": csrf_token,
            }
        ),
        201,
    )


@web_blueprint.post("/api/password/generate")
def generate_password():
    """Generate a secure password using the existing core generator."""

    request_data = request.get_json(silent=True) or {}

    length = request_data.get("length", 20)
    include_symbols = request_data.get("include_symbols", True)

    try:
        password = current_app.extensions["vault_manager"].generate_password(
            length=length,
            include_symbols=bool(include_symbols),
        )
    except (TypeError, ValueError) as error:
        return (
            jsonify(
                {
                    "success": False,
                    "error": str(error),
                }
            ),
            400,
        )

    return jsonify(
        {
            "success": True,
            "password": password,
        }
    )
