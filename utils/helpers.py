"""
utils/helpers.py
================================================================
General-purpose helper functions shared across route modules:
input validation and safe image-upload handling.
================================================================
"""

import os
import re
import uuid

from flask import current_app
from werkzeug.utils import secure_filename

EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def is_valid_email(email):
    """Basic structural email validation (mirrors the client-side check)."""
    return bool(email) and bool(EMAIL_PATTERN.match(email))


def allowed_image(filename):
    """Whether an uploaded filename has an approved image extension."""
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]


def save_post_image(file_storage):
    """Persist an uploaded post image to disk and return its static path.

    Returns None if no file was supplied. Filenames are randomized to
    avoid collisions and to prevent path-traversal / overwrite issues
    from user-controlled filenames.
    """
    if not file_storage or file_storage.filename == "":
        return None

    if not allowed_image(file_storage.filename):
        raise ValueError("Unsupported image type. Please upload a PNG, JPG, GIF, or WEBP file.")

    safe_name = secure_filename(file_storage.filename)
    ext = safe_name.rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)
    file_storage.save(os.path.join(upload_folder, unique_name))

    # Stored relative to /static so templates can do url_for('static', filename=...)
    return f"images/uploads/{unique_name}"


def delete_post_image(image_path):
    """Remove a previously uploaded post image from disk, if it exists."""
    if not image_path or "uploads/" not in image_path:
        return  # never delete bundled/demo images, only user uploads
    absolute_path = os.path.join(current_app.root_path, "static", image_path)
    if os.path.isfile(absolute_path):
        try:
            os.remove(absolute_path)
        except OSError:
            pass
