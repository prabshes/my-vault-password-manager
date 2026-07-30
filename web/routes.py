from flask import Blueprint, render_template


web_blueprint = Blueprint("web", __name__)


@web_blueprint.get("/")
def index():
    """Display the initial My Vault web page."""

    return render_template("index.html")
