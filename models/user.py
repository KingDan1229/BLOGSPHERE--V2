"""
models/user.py
================================================================
User model: registered accounts, authentication credentials, and
profile information.
================================================================
"""

from datetime import datetime, timezone

from werkzeug.security import generate_password_hash, check_password_hash

from models import db


class User(db.Model):
    """A registered BlogSphere user/author."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # One user can author many posts and write many comments.
    posts = db.relationship(
        "Post", back_populates="author", cascade="all, delete-orphan", lazy="dynamic"
    )
    comments = db.relationship(
        "Comment", back_populates="author", cascade="all, delete-orphan", lazy="dynamic"
    )

    # ------------------------------------------------------------------
    # Password helpers
    # ------------------------------------------------------------------
    def set_password(self, raw_password):
        """Hash and store a plaintext password. Never store plaintext."""
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        """Verify a plaintext password against the stored hash."""
        return check_password_hash(self.password_hash, raw_password)

    # ------------------------------------------------------------------
    # Presentation helpers
    # ------------------------------------------------------------------
    @property
    def initials(self):
        """Two-letter initials used for the circular avatar badge."""
        parts = [p for p in self.full_name.strip().split() if p]
        if not parts:
            return self.username[:1].upper() if self.username else "?"
        if len(parts) == 1:
            return parts[0][0].upper()
        return (parts[0][0] + parts[-1][0]).upper()

    def __repr__(self):
        return f"<User {self.username}>"
