"""
db.py - StudiaKair
------------------
Initialises the SQLAlchemy instance.
This file is kept separate so that model.py and main.py
can both import `db` without creating circular imports.
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
