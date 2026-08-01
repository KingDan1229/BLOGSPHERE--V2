"""
models/category.py
================================================================
Category model used to classify and filter blog posts.
================================================================
"""

from models import db


class Category(db.Model):
    """A topical category posts can be filed under (e.g. Technology)."""

    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)

    # Bootstrap Icons class + accent color used consistently wherever
    # a category badge/pill/icon is rendered across the site.
    icon = db.Column(db.String(50), default="bi-tag")
    color = db.Column(db.String(20), default="primary")

    posts = db.relationship("Post", back_populates="category", lazy="dynamic")

    def __repr__(self):
        return f"<Category {self.name}>"
