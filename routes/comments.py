"""
routes/comments.py
================================================================
Comment creation/deletion blueprint.
================================================================
"""

from flask import Blueprint, request, redirect, url_for, flash, abort, jsonify, render_template

from models import db
from models.post import Post
from models.comment import Comment
from utils.decorators import login_required, get_current_user

comments_bp = Blueprint("comments", __name__)


@comments_bp.route("/post/<int:post_id>/comments", methods=["POST"])
@login_required
def add_comment(post_id):
    """Add a comment to a post."""
    post = db.session.get(Post, post_id) or abort(404)
    current_user = get_current_user()

    text = request.form.get("comment", "").strip()
    is_ajax = request.headers.get("X-Requested-With") == "fetch"

    if not text:
        if is_ajax:
            return jsonify(error="Please write a comment before submitting."), 400
        flash("Please write a comment before submitting.", "warning")
        return redirect(url_for("posts.post_detail", post_id=post.id))

    comment = Comment(post_id=post.id, user_id=current_user.id, comment=text)
    db.session.add(comment)
    db.session.commit()

    # Progressive enhancement: post.js sends this header via fetch() so the
    # new comment is inserted in place instead of reloading/scrolling the page.
    # Without JS, the form still works normally via the redirect below.
    if is_ajax:
        html = render_template("partials/_comment_item.html", comment=comment, current_user=current_user)
        return jsonify(html=html, comment_count=post.comment_count)

    return redirect(url_for("posts.post_detail", post_id=post.id) + "#comments")


@comments_bp.route("/comments/<int:comment_id>/delete", methods=["POST"])
@login_required
def delete_comment(comment_id):
    """Delete a comment. Only the comment's author may delete it."""
    comment = db.session.get(Comment, comment_id) or abort(404)
    current_user = get_current_user()
    is_ajax = request.headers.get("X-Requested-With") == "fetch"

    if comment.user_id != current_user.id:
        if is_ajax:
            return jsonify(error="You can only delete your own comments."), 403
        flash("You can only delete your own comments.", "danger")
        return redirect(url_for("posts.post_detail", post_id=comment.post_id))

    post_id = comment.post_id
    db.session.delete(comment)
    db.session.commit()

    if is_ajax:
        post = db.session.get(Post, post_id)
        return jsonify(comment_count=post.comment_count)

    flash("Comment deleted.", "success")
    return redirect(url_for("posts.post_detail", post_id=post_id) + "#comments")
