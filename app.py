"""
app.py
================================================================
BlogSphere - Flask application entry point.

Run with:
    python app.py

This wires together configuration, the database, blueprints
(modular route groups), and template-wide context (current user,
categories for the navbar, etc.). Run directly, it starts Flask's
built-in development server.
================================================================
"""

import os

from flask import Flask

from config import config_by_name
from models import db
from utils.decorators import get_current_user


def create_app(config_name=None):
    """Application factory: builds and configures the Flask app."""
    config_name = config_name or os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, config_by_name["default"]))

    # Make sure the instance folder (holds the SQLite file) exists.
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)

    register_blueprints(app)
    register_context_processors(app)

    with app.app_context():
        db.create_all()
        from database.seed import seed_database
        seed_database()

    return app


def register_blueprints(app):
    """Register every feature blueprint (modular routes)."""
    from routes.auth import auth_bp
    from routes.posts import posts_bp
    from routes.categories import categories_bp
    from routes.comments import comments_bp
    from routes.profile import profile_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(posts_bp)
    app.register_blueprint(categories_bp)
    app.register_blueprint(comments_bp)
    app.register_blueprint(profile_bp)


def register_context_processors(app):
    """Expose shared values to every template without repeating queries in each route."""

    @app.context_processor
    def inject_globals():
        from models.category import Category
        return {
            "current_user": get_current_user(),
            "nav_categories": Category.query.order_by(Category.name).all(),
        }


# Module-level app instance so `flask run` / WSGI servers can import it directly.
app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
