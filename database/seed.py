"""
database/seed.py
================================================================
Seeds the database with the default categories BlogSphere ships
with, plus a small set of demo posts so the app is not an empty
shell on first run. Seeding is idempotent: it checks what already
exists before inserting anything, so it is safe to call every time
the app starts.
================================================================
"""

from datetime import datetime, timezone

from models import db
from models.category import Category
from models.user import User
from models.post import Post

# (name, bootstrap-icon class, bootstrap color) — mirrors the category
# pills/icons already designed into the original front end.
DEFAULT_CATEGORIES = [
    ("Technology", "bi-laptop", "primary"),
    ("Lifestyle", "bi-flower1", "success"),
    ("Travel", "bi-airplane", "warning"),
    ("Food", "bi-egg-fried", "danger"),
    ("Health", "bi-heart-pulse", "info"),
    ("Business", "bi-briefcase", "secondary"),
]

DEMO_POSTS = [
    {
        "title": "Top 5 Tips for Web Development in 2026",
        "category": "Technology",
        "image": "images/post1.jfif",
        "content": (
            "Web development is constantly evolving. In this article, we explore the "
            "top five tips that every developer should know this year: embrace semantic "
            "HTML, keep your JavaScript modular, design mobile-first, optimize images "
            "before you ship them, and always validate input on both the client and the "
            "server. None of these ideas are new, but revisiting the fundamentals is "
            "often what separates a good project from a great one."
        ),
    },
    {
        "title": "How to Stay Productive Every Day",
        "category": "Lifestyle",
        "image": "images/post2.jfif",
        "content": (
            "Productivity is not about doing more, it's about doing what matters. Start "
            "your day with a short plan, protect a block of deep-focus time, and give "
            "yourself permission to stop when the plan is done. Small, consistent habits "
            "beat heroic bursts of effort almost every time."
        ),
    },
    {
        "title": "Best Summer Destinations for 2026",
        "category": "Travel",
        "image": "images/post3.jfif",
        "content": (
            "Planning your summer vacation? We've rounded up a few favorites for this "
            "year: quiet coastal towns for slow mornings, mountain trails for the more "
            "adventurous, and a handful of cities worth visiting purely for the food. "
            "Wherever you go, book accommodations early; the good places fill up fast."
        ),
    },
]


def seed_database():
    """Populate categories and, on a fresh database, a few demo posts."""

    # ---- Categories -----------------------------------------------
    for name, icon, color in DEFAULT_CATEGORIES:
        if not Category.query.filter_by(name=name).first():
            db.session.add(Category(name=name, icon=icon, color=color))
    db.session.commit()

    # ---- Demo content (only if the database has no posts at all) --
    if Post.query.first() is not None:
        return

    demo_author = User.query.filter_by(username="blogsphere_team").first()
    if demo_author is None:
        demo_author = User(
            full_name="BlogSphere Team",
            username="blogsphere_team",
            email="team@blogsphere.example",
        )
        demo_author.set_password("ChangeMe123!")
        db.session.add(demo_author)
        db.session.commit()

    for entry in DEMO_POSTS:
        category = Category.query.filter_by(name=entry["category"]).first()
        db.session.add(
            Post(
                title=entry["title"],
                content=entry["content"],
                image=entry.get("image"),
                author_id=demo_author.id,
                category_id=category.id,
                created_at=datetime.now(timezone.utc),
            )
        )
    db.session.commit()
