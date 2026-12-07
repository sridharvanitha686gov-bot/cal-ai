"""Database initialisation / bootstrap script.

Run this once after configuring ``.env`` (or any time you need to create the
schema for a fresh database)::

    python init_db.py

It is idempotent: existing tables and data are left untouched. The app creates
its single local owner automatically, so no account is required to open the UI.
You can optionally personalise that owner (display name/email) or reset its
password, which is useful if you later enable the legacy sign-in flow::

    python init_db.py --email you@example.com --name "Your Name" --password "..."

Leave the flags out to just prepare the database and open the app at
``http://127.0.0.1:5000``.

The same schema is created automatically when the app starts, so this script is
optional - it exists so you can prepare the database, verify connectivity and
bootstrap the owner without starting the web server.
"""
from __future__ import annotations

import argparse
import getpass
import sys

from dotenv import load_dotenv

load_dotenv()

from app import create_app  # noqa: E402  (after .env is loaded)
from app.extensions import db  # noqa: E402
from app.models import User  # noqa: E402
from config import BASE_DIR  # noqa: E402


def _mask_uri(uri: str) -> str:
    """Hide credentials when printing a database URL."""
    if "@" in uri and "://" in uri:
        scheme, rest = uri.split("://", 1)
        return f"{scheme}://***@{rest.split('@', 1)[1]}"
    return uri


def _ensure_directories() -> None:
    for name in ("instance", "uploads"):
        path = BASE_DIR / name
        path.mkdir(parents=True, exist_ok=True)
        print(f"  directory  {path}")


def _describe_tables() -> None:
    from sqlalchemy import inspect

    inspector = inspect(db.engine)
    tables = sorted(inspector.get_table_names())
    if tables:
        print(f"  tables     {', '.join(tables)}")
    else:  # pragma: no cover - create_all should have created them
        print("  tables     (none)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create the CalAI database schema.")
    parser.add_argument("--email", help="Owner email (creates the account if missing).")
    parser.add_argument("--name", help="Owner display name.")
    parser.add_argument("--password", help="Owner password (prompted when omitted).")
    parser.add_argument(
        "--force-password",
        action="store_true",
        help="Reset the owner password if the account already exists.",
    )
    args = parser.parse_args()

    app = create_app()

    with app.app_context():
        print(f"Initialising {app.config.get('APP_NAME')} database")
        print(f"  database   {_mask_uri(app.config.get('SQLALCHEMY_DATABASE_URI', ''))}")
        _ensure_directories()

        db.create_all()
        _describe_tables()

        existing = User.query.count()
        print(f"  owners     {existing}")

        email = (args.email or "").strip().lower()
        if email:
            name = (args.name or "").strip() or "Workspace Owner"
            password = args.password
            if not password:
                password = getpass.getpass("Password (min 8 chars): ")
                confirm = getpass.getpass("Confirm password: ")
                if password != confirm:
                    print("ERROR: passwords do not match.", file=sys.stderr)
                    return 1
            if len(password) < 8:
                print("ERROR: password must be at least 8 characters.", file=sys.stderr)
                return 1

            user = User.query.filter_by(email=email).first()
            if user:
                if args.force_password:
                    user.set_password(password)
                    user.name = name
                    db.session.commit()
                    print(f"  owner      {email} (password reset)")
                else:
                    print(f"  owner      {email} already exists (left unchanged)")
            else:
                # With AUTO_LOGIN=1 the app creates a placeholder owner at
                # startup; personalise it instead of creating a second owner.
                placeholder = User.query.filter_by(email="owner@localhost").first()
                if placeholder and User.query.count() == 1:
                    placeholder.email = email
                    placeholder.name = name[:120]
                    placeholder.set_password(password)
                    db.session.commit()
                    print(f"  owner      {email} (local owner personalised)")
                else:
                    user = User(email=email, name=name[:120], role="owner")
                    user.set_password(password)
                    db.session.add(user)
                    db.session.commit()
                    print(f"  owner      {email} created")
        else:
            owner = User.query.order_by(User.id.asc()).first()
            if owner:
                print(f"  local      {owner.email} ({owner.name}) - no sign-in required")
            print("  next step  open http://127.0.0.1:5000")

    print("Done.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
