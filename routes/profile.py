"""
routes/profile.py
================================================================
User profile viewing and editing blueprint.
================================================================
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash

from models import db
from models.user import User
from models.post import Post
from utils.decorators import login_required, get_current_user
from utils.helpers import is_valid_email

profile_bp = Blueprint("profile", __name__)


@profile_bp.route("/profile")
@login_required
def view_profile():
    """Show the logged-in user's profile and their published posts."""
    current_user = get_current_user()
    user_posts = (
        Post.query.filter_by(author_id=current_user.id)
        .order_by(Post.created_at.desc())
        .all()
    )
    total_likes = sum(post.like_count for post in user_posts)
    return render_template(
        "profile.html", user=current_user, posts=user_posts, total_likes=total_likes
    )


@profile_bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    """Edit the logged-in user's profile details, with optional password change."""
    current_user = get_current_user()

    if request.method == "POST":
        full_name = request.form.get("fullName", "").strip()
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        new_password = request.form.get("newPassword", "")
        confirm_password = request.form.get("confirmPassword", "")

        errors = {}
        if not full_name:
            errors["fullName"] = "Please enter your full name."
        if not username:
            errors["username"] = "Please enter your username."
        elif (
            username.lower() != current_user.username.lower()
            and User.query.filter(db.func.lower(User.username) == username.lower()).first()
        ):
            errors["username"] = "That username is already taken."
        if not email or not is_valid_email(email):
            errors["email"] = "Please enter a valid email."
        elif (
            email != current_user.email.lower()
            and User.query.filter(db.func.lower(User.email) == email).first()
        ):
            errors["email"] = "That email is already registered."

        if new_password or confirm_password:
            if len(new_password) < 8:
                errors["newPassword"] = "New password must be at least 8 characters."
            elif new_password != confirm_password:
                errors["confirmPassword"] = "Passwords do not match."

        if errors:
            return render_template("profile_edit.html", user=current_user, errors=errors), 400

        current_user.full_name = full_name
        current_user.username = username
        current_user.email = email
        if new_password:
            current_user.set_password(new_password)
        db.session.commit()

        flash("Profile updated successfully!", "success")
        return redirect(url_for("profile.view_profile"))

    return render_template("profile_edit.html", user=current_user, errors={})
