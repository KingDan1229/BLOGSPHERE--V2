"""
models/post.py
================================================================
Post model: the core content type of BlogSphere, plus the
many-to-many "likes" association table between users and posts.

The Post <-> Like relationship is not explicitly listed in the
original spec's database design table, but the existing UI (post
cards with a heart/like button) depends on it, so a lightweight
association table is added here to preserve that feature rather
than removing working functionality.
================================================================
"""

from datetime import datetime, timezone

from models import db

# Association table for the many-to-many "likes" relationship.
# Kept as a plain Table (not a full model) since it only needs to
# record which users liked which posts.
post_likes = db.Table(
    "post_likes",
    db.Column("user_id", db.Integer, db.ForeignKey("users.id"), primary_key=True),
    db.Column("post_id", db.Integer, db.ForeignKey("posts.id"), primary_key=True),
)


class Post(db.Model):
    """A single blog post/article."""

    __tablename__ = "posts"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(255), nullable=True)  # relative static path

    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, nullable=True)

    author = db.relationship("User", back_populates="posts")
    category = db.relationship("Category", back_populates="posts")
    comments = db.relationship(
        "Comment", back_populates="post", cascade="all, delete-orphan", lazy="dynamic"
    )
    liked_by = db.relationship(
        "User", secondary=post_likes, backref=db.backref("liked_posts", lazy="dynamic")
    )

    # ------------------------------------------------------------------
    # Convenience helpers used by templates
    # ------------------------------------------------------------------
    @property
    def like_count(self):
        return len(self.liked_by)

    @property
    def comment_count(self):
        return self.comments.count()

    def is_liked_by(self, user):
        if not user:
            return False
        return any(u.id == user.id for u in self.liked_by)

    def excerpt(self, length=150):
        """Plain-text preview of the post body for card/listing views."""
        text = self.content.strip()
        if len(text) <= length:
            return text
        return text[:length].rstrip() + "..."

    def __repr__(self):
        return f"<Post {self.id}: {self.title!r}>"
