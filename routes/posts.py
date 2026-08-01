"""
routes/posts.py
================================================================
Core post blueprint: home feed, individual post view, create/edit/
delete (with ownership checks), like toggling, and keyword search.
================================================================
"""

from datetime import datetime, timezone

from flask import (
    Blueprint, render_template, request, redirect, url_for, flash, abort, jsonify
)

from models import db
from models.post import Post
from models.category import Category
from models.comment import Comment
from utils.decorators import login_required, get_current_user
from utils.helpers import save_post_image, delete_post_image

posts_bp = Blueprint("posts", __name__)


def _get_valid_category(category_id):
    """Safely resolve a category_id form value to a Category, or None."""
    try:
        return db.session.get(Category, int(category_id))
    except (ValueError, TypeError):
        return None


@posts_bp.route("/")
def home():
    """Landing page: hero carousel + the latest published posts."""
    latest_posts = Post.query.order_by(Post.created_at.desc()).limit(6).all()
    categories = Category.query.order_by(Category.name).all()
    return render_template("index.html", posts=latest_posts, categories=categories)


@posts_bp.route("/post/<int:post_id>")
def post_detail(post_id):
    """Full view of a single post, including its comments."""
    post = db.session.get(Post, post_id) or abort(404)
    comments = post.comments.order_by(Comment.created_at.desc()).all()
    return render_template("post_detail.html", post=post, comments=comments)


@posts_bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
    """Create a new post (title, category, content, optional image)."""
    categories = Category.query.order_by(Category.name).all()
    current_user = get_current_user()

    if request.method == "POST":
        title = request.form.get("postTitle", "").strip()
        category_id = request.form.get("postCategory", "")
        content = request.form.get("postContent", "").strip()
        image_file = request.files.get("postImage")

        errors = {}
        if not title:
            errors["title"] = "Please enter a title."
        if not category_id:
            errors["category"] = "Please select a category."
        elif not _get_valid_category(category_id):
            errors["category"] = "Please select a valid category."
        if not content:
            errors["content"] = "Please enter some content."

        image_path = None
        if not errors and image_file and image_file.filename:
            try:
                image_path = save_post_image(image_file)
            except ValueError as exc:
                errors["image"] = str(exc)

        if errors:
            return render_template(
                "create.html", categories=categories, errors=errors,
                form_data={"title": title, "category_id": category_id, "content": content},
                editing=False,
            ), 400

        post = Post(
            title=title,
            content=content,
            image=image_path,
            author_id=current_user.id,
            category_id=int(category_id),
        )
        db.session.add(post)
        db.session.commit()

        flash("Post published successfully!", "success")
        return redirect(url_for("posts.post_detail", post_id=post.id))

    return render_template(
        "create.html", categories=categories, errors={}, form_data={}, editing=False
    )


@posts_bp.route("/post/<int:post_id>/edit", methods=["GET", "POST"])
@login_required
def edit(post_id):
    """Edit an existing post. Only the original author may edit it."""
    post = db.session.get(Post, post_id) or abort(404)
    current_user = get_current_user()

    if post.author_id != current_user.id:
        flash("You can only edit your own posts.", "danger")
        return redirect(url_for("posts.post_detail", post_id=post.id))

    categories = Category.query.order_by(Category.name).all()

    if request.method == "POST":
        title = request.form.get("postTitle", "").strip()
        category_id = request.form.get("postCategory", "")
        content = request.form.get("postContent", "").strip()
        image_file = request.files.get("postImage")
        remove_image = request.form.get("removeImage") == "on"

        errors = {}
        if not title:
            errors["title"] = "Please enter a title."
        if not category_id:
            errors["category"] = "Please select a category."
        elif not _get_valid_category(category_id):
            errors["category"] = "Please select a valid category."
        if not content:
            errors["content"] = "Please enter some content."

        new_image_path = None
        if not errors and image_file and image_file.filename:
            try:
                new_image_path = save_post_image(image_file)
            except ValueError as exc:
                errors["image"] = str(exc)

        if errors:
            return render_template(
                "create.html", categories=categories, errors=errors,
                form_data={"title": title, "category_id": category_id, "content": content},
                editing=True, post=post,
            ), 400

        if new_image_path:
            delete_post_image(post.image)
            post.image = new_image_path
        elif remove_image:
            delete_post_image(post.image)
            post.image = None

        post.title = title
        post.content = content
        post.category_id = int(category_id)
        post.updated_at = datetime.now(timezone.utc)
        db.session.commit()

        flash("Post updated successfully!", "success")
        return redirect(url_for("posts.post_detail", post_id=post.id))

    return render_template(
        "create.html", categories=categories, errors={},
        form_data={"title": post.title, "category_id": post.category_id, "content": post.content},
        editing=True, post=post,
    )


@posts_bp.route("/post/<int:post_id>/delete", methods=["POST"])
@login_required
def delete(post_id):
    """Delete a post. Only the original author may delete it."""
    post = db.session.get(Post, post_id) or abort(404)
    current_user = get_current_user()

    if post.author_id != current_user.id:
        flash("You can only delete your own posts.", "danger")
        return redirect(url_for("posts.post_detail", post_id=post.id))

    delete_post_image(post.image)
    db.session.delete(post)
    db.session.commit()

    flash("Post deleted successfully.", "success")
    return redirect(url_for("profile.view_profile"))


@posts_bp.route("/post/<int:post_id>/like", methods=["POST"])
@login_required
def toggle_like(post_id):
    """Like or unlike a post, then return to wherever the request came from."""
    post = db.session.get(Post, post_id) or abort(404)
    current_user = get_current_user()

    if post.is_liked_by(current_user):
        post.liked_by.remove(current_user)
    else:
        post.liked_by.append(current_user)
    db.session.commit()

    # Progressive enhancement: post.js sends this header via fetch() so the
    # like button can update instantly without reloading/scrolling the page.
    # Without JS, the form still works normally via the redirect below.
    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify(liked=post.is_liked_by(current_user), like_count=post.like_count)

    next_url = request.form.get("next") or request.referrer or url_for("posts.post_detail", post_id=post.id)
    return redirect(next_url)


@posts_bp.route("/search")
def search():
    """Search posts by title or content keyword."""
    query = request.args.get("q", "").strip()
    results = []
    if query:
        like_pattern = f"%{query}%"
        results = (
            Post.query.filter(
                db.or_(Post.title.ilike(like_pattern), Post.content.ilike(like_pattern))
            )
            .order_by(Post.created_at.desc())
            .all()
        )
    return render_template("categories.html", posts=results, active_category=None,
                            search_query=query, categories=Category.query.order_by(Category.name).all())
