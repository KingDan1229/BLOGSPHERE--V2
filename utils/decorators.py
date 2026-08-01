"""
utils/decorators.py
================================================================
Session-based authentication helpers.

BlogSphere uses Flask's built-in signed-cookie session (Flask
Session) to track the logged-in user. `session['user_id']` is set
on login and cleared on logout; `login_required` protects routes
that need an authenticated user, and `get_current_user` exposes the
current user's row for use throughout the app (including in
templates, via the `inject_current_user` context processor
registered in app.py).
================================================================
"""

from functools import wraps

from flask import session, redirect, url_for, flash, request

from models import db
from models.user import User


def get_current_user():
    """Return the logged-in User object, or None if no one is logged in."""
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return db.session.get(User, user_id)


def login_required(view_func):
    """Redirect anonymous visitors to the login page.

    Protected pages require authentication; unauthorized users are
    redirected to Login, per the session-management requirements in
    the project specification. The originally requested URL is kept
    so the user lands back where they intended after logging in.
    """

    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view_func(*args, **kwargs)

    return wrapped
