"""
admin.py - StudiaKair
----------------------
Handles admin authentication.

How it works:
  - The admin visits /admin/login and enters a secret code
  - If the code is correct, a session variable is set: session["is_admin"] = True
  - Protected routes call require_admin() to check the session
  - The admin can view, update, delete any entry from data.html
  - The admin can also export the database to CSV
"""

import os
import functools
from flask import session, redirect, url_for, flash


# ─────────────────────────────────────────────────────────
# Admin secret code
# Read from environment variable for security.
# If not set, falls back to the default below (change this!)
# ─────────────────────────────────────────────────────────
ADMIN_CODE = os.environ.get("STUDIAKAIR_ADMIN_CODE", "Inf232")


def is_admin():
    """Returns True if the current session belongs to an admin."""
    return session.get("is_admin", False)


def require_admin(f):
    """
    Decorator for admin-only routes.
    Usage:
        @app.route("/admin/data")
        @require_admin
        def data():
            ...
    If the user is not an admin, they are redirected to the login page.
    """
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        if not is_admin():
            flash("You must be an admin to access this page.", "warning")
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return decorated
