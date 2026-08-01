# BlogSphere

BlogSphere is a full-stack blogging platform built with **Flask**, **SQLAlchemy**,
and **SQLite**. Users can register, log in, write and publish posts, browse and
search articles by category or keyword, comment, like posts, and manage their
own profile.

This project began as a static HTML/CSS/JS front-end prototype (with fake,
`localStorage`-based "authentication" and no real backend) and has been
rebuilt into a complete, working Flask application while preserving the
original visual design.

---

## Features

- **Authentication** - Register, log in, and log out with server-side
  sessions. Passwords are hashed with Werkzeug's `generate_password_hash`
  (never stored or compared in plaintext).
- **Posts** - Create, view, edit, and delete posts. Each post has a title,
  category, rich text content, and an optional cover image. Only the
  original author can edit or delete their own post.
- **Comments** - Logged-in users can comment on any post and delete their
  own comments.
- **Likes** - Logged-in users can like/unlike a post.
- **Categories** - Browse posts by category, with category pills throughout
  the site.
- **Search** - Search posts by title or content keyword.
- **Profile** - View your own posts and stats (post count, total likes) and
  edit your account details (name, username, email, password).
- **Session-protected routes** - Creating, editing, deleting, liking, and
  commenting all require login; anonymous visitors are redirected to Login.

## Project structure

```
blogsphere/
├── app.py                 # Application factory & entry point (python app.py)
├── config.py               # Configuration (dev/production)
├── requirements.txt
├── models/                 # SQLAlchemy models
│   ├── user.py
│   ├── post.py
│   ├── category.py
│   └── comment.py
├── routes/                 # Modular blueprints
│   ├── auth.py              # signup / login / logout
│   ├── posts.py             # home, post detail, create/edit/delete, search, like
│   ├── categories.py        # browse & filter by category
│   ├── comments.py          # add / delete comments
│   └── profile.py           # view & edit profile
├── utils/
│   ├── decorators.py        # @login_required, get_current_user()
│   └── helpers.py           # validation, image upload handling
├── database/
│   └── seed.py               # seeds default categories & demo posts
├── instance/                 # SQLite database file lives here (auto-created, gitignored)
├── templates/                # Jinja2 templates (base.html + per-page templates)
└── static/
    ├── css/                   # base.css (shared nav/footer) + per-page stylesheets
    ├── js/                    # main.js, auth.js, create.js
    ├── images/                # bundled demo images + images/uploads/ (user uploads)
    └── fonts/
```

## Getting started

1. **Install dependencies** (Python 3.10+ recommended):
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the app**:
   ```bash
   python app.py
   ```
   The first run automatically creates `instance/blogsphere.db`, creates all
   tables, and seeds the default categories plus a few demo posts.

3. Open **http://127.0.0.1:5000** in your browser.

A demo account is seeded for convenience:
- Username: `blogsphere_team`
- Email: `team@blogsphere.example`
- Password: `ChangeMe123!`

## Architecture notes & engineering decisions

- **Session-based auth**: Flask's signed-cookie session stores `user_id`.
  `@login_required` (in `utils/decorators.py`) protects any route that
  requires a logged-in user and redirects anonymous visitors to `/login`.
- **Likes**: the original spec's database design didn't list a `likes`
  table, but the existing UI clearly depended on a working like button, so
  a lightweight `post_likes` many-to-many association table was added
  rather than dropping the feature.
- **Individual post view** (`/post/<id>`) is a new page - the original
  prototype's "Read More" buttons and category-page comment sections were
  never wired up to anything. Post detail, commenting, and liking now all
  live on this page.
- **One CSS/JS framework**: the original app mixed Bootstrap 4 (local
  files + jQuery, on the home page) with Bootstrap 5 (CDN, on the other
  three pages). Everything now runs on Bootstrap 5 + Bootstrap Icons via
  CDN for consistency, and the unused local Bootstrap 4/jQuery/FontAwesome
  files were removed.
- **De-duplicated CSS**: `.topbar`, `.brand`, `.topnav`, `.profile-*`, and
  `.footer` were previously copy-pasted (with drifting colors/values)
  across `index.css`, `create.css`, and `profile.css`, and were missing
  entirely from `categories.html`. They now live once in `static/css/base.css`,
  included on every page via `templates/base.html`. Shared post-card /
  comment / like styling similarly now lives once in `static/css/posts.css`.
- **Forms over ad-hoc AJAX**: the prototype simulated likes/comments/posts
  entirely in `localStorage`. The rebuilt app uses standard HTML forms that
  POST to Flask routes and redirect back (comments, likes, delete), which
  is simpler and more robust than hand-rolled `fetch` calls, while still
  keeping small client-side JS for non-critical UI polish (menu toggle,
  profile dropdown, inline form validation).
- **Image uploads**: post cover images are optional; uploaded files are
  renamed to a random filename and validated by extension before being
  saved to `static/images/uploads/`.

## Tech stack

- Flask 3 (application factory pattern, Blueprints)
- Flask-SQLAlchemy (SQLite by default; swappable via `DATABASE_URL`)
- Werkzeug security helpers (password hashing)
- Jinja2 templates with a single shared `base.html` layout
- Bootstrap 5 + Bootstrap Icons (CDN)
