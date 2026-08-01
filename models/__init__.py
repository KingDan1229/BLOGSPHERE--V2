"""
models/__init__.py
================================================================
Creates the single SQLAlchemy instance shared by every model and
by app.py. Models are imported here so that `db.create_all()`
(called from app.py) is able to discover every table.
================================================================
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import models AFTER `db` is defined so they can use it, and so that
# app.py only needs `from models import db` to register every table.
from models.user import User          # noqa: E402,F401
from models.category import Category  # noqa: E402,F401
from models.post import Post, post_likes  # noqa: E402,F401
from models.comment import Comment    # noqa: E402,F401
