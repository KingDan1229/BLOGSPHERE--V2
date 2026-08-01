"""
routes/categories.py
================================================================
Category browsing/filtering blueprint.
================================================================
"""

from flask import Blueprint, render_template, request

from models.post import Post
from models.category import Category

categories_bp = Blueprint("categories", __name__)


@categories_bp.route("/categories")
def list_posts():
    """Show all posts, optionally filtered to a single category.

    Preserves the original link pattern of `?category=<name>` so
    existing "Browse by Category" links continue to work unchanged.
    """
    category_name = request.args.get("category", "").strip()
    categories = Category.query.order_by(Category.name).all()

    query = Post.query
    active_category = None
    if category_name:
        active_category = Category.query.filter_by(name=category_name).first()
        if active_category:
            query = query.filter_by(category_id=active_category.id)
        else:
            query = query.filter(False)  # unknown category -> no results

    posts = query.order_by(Post.created_at.desc()).all()

    return render_template(
        "categories.html",
        posts=posts,
        categories=categories,
        active_category=category_name or None,
        search_query=None,
    )
