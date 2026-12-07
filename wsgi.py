"""WSGI callable for hosts that manage their own server (gunicorn, uWSGI...).

On Windows use ``python serve.py`` (Waitress) instead.
"""
from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()

from app import create_app  # noqa: E402

app = create_app()
