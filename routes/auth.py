"""
routes/auth.py
================================================================
Authentication blueprint: registration, login, and logout.

Implements the session-management requirements from the spec:
  - Login creates a session.
  - Logout destroys the session.
  - Passwords are hashed, never stored or compared in plaintext.
  - Server-side input validation backs up the client-side checks.
================================================================
"""

from flask import (
    Blueprint, render_template, request, redirect, url_for, session, flash
)

from models import db
from models.user import User
from utils.helpers import is_valid_email

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    """Create a new account."""
    # Already logged in? No need to sign up again.
    if "user_id" in session:
        return redirect(url_for("posts.home"))

    if request.method == "POST":
        full_name = request.form.get("fullName", "").strip()
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirmPassword", "")

        errors = {}

        if not full_name:
            errors["fullName"] = "Please enter your full name."
        if not username:
            errors["username"] = "Please enter your username."
        elif User.query.filter(db.func.lower(User.username) == username.lower()).first():
            errors["username"] = "That username is already taken."
        if not email:
            errors["email"] = "Please enter your email."
        elif not is_valid_email(email):
            errors["email"] = "Please enter a valid email address."
        elif User.query.filter(db.func.lower(User.email) == email).first():
            errors["email"] = "That email is already registered."
        if len(password) < 8:
            errors["password"] = "Password must be at least 8 characters."
        if confirm_password != password or not confirm_password:
            errors["confirmPassword"] = "Passwords do not match."

        if errors:
            return render_template(
                "signup.html", errors=errors,
                form_data={"fullName": full_name, "username": username, "email": email},
            ), 400

        # Create and persist the new user with a securely hashed password.
        user = User(full_name=full_name, username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        # Log the new user straight in (creates the session).
        session["user_id"] = user.id
        flash(f"Welcome to BlogSphere, {user.full_name}!", "success")
        return redirect(url_for("posts.home"))

    return render_template("signup.html", errors={}, form_data={})


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Authenticate an existing user and create their session."""
    if "user_id" in session:
        return redirect(url_for("posts.home"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        errors = {}
        if not username:
            errors["username"] = "Please enter your username."
        if not email or not is_valid_email(email):
            errors["email"] = "Please enter a valid email."
        if not password:
            errors["password"] = "Please enter your password."

        user = None
        if not errors:
            # A user must match username AND email AND password, matching
            # the fields presented on the login form.
            user = User.query.filter(
                db.func.lower(User.username) == username.lower(),
                db.func.lower(User.email) == email,
            ).first()
            if not user or not user.check_password(password):
                message = "Username, email, or password is incorrect."
                errors["username"] = message
                errors["email"] = message
                errors["password"] = message
                user = None

        if errors:
            return render_template(
                "login.html", errors=errors,
                form_data={"username": username, "email": email},
            ), 400

        # Valid credentials: create the session.
        session["user_id"] = user.id
        flash(f"Welcome back, {user.full_name}!", "success")

        next_url = request.args.get("next")
        return redirect(next_url or url_for("posts.home"))

    return render_template("login.html", errors={}, form_data={})


@auth_bp.route("/logout")
def logout():
    """Destroy the current session."""
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("posts.home"))
