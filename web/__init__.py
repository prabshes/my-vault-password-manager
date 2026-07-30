from flask import Flask


def create_app() -> Flask:
    """Create and configure the My Vault web application."""

    app = Flask(__name__)

    from web.routes import web_blueprint

    app.register_blueprint(web_blueprint)

    return app
