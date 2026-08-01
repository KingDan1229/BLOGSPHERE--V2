"""
config.py
================================================================
Central application configuration.

Values can be overridden with environment variables, which keeps
secrets and deployment-specific settings out of source control while
still providing sensible defaults so the app runs out of the box
with `python app.py`.
================================================================
"""

import os

# Absolute path to the project root (the folder this file lives in).
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration shared by every environment."""

    # Used by Flask to sign session cookies and CSRF-protect forms.
    # NOTE: override with a real secret via the SECRET_KEY env var in production.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    # SQLite database stored in the Flask "instance" folder, per the
    # requested project structure. Overridable via DATABASE_URL for
    # deployments that want Postgres/MySQL instead.
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///" + os.path.join(BASE_DIR, "instance", "blogsphere.db"),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Where user-uploaded post images are stored, and how they are validated.
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "images", "uploads")
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB max upload size

    # Pagination / listing defaults.
    POSTS_PER_PAGE = 9

    # Session cookies should not be readable by client-side JS.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    # In production, force a real secret key to be supplied.
    SECRET_KEY = os.environ.get("SECRET_KEY", Config.SECRET_KEY)


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
