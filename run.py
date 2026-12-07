"""Development entry point.

    python run.py

Serves the app at http://127.0.0.1:5000. The reloader is intentionally
disabled so that only one APScheduler instance runs per process.
"""
from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

from app import create_app  # noqa: E402  (after .env is loaded)

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0").strip().lower() in {"1", "true", "yes"}
    app.run(host="127.0.0.1", port=port, debug=debug, use_reloader=False)
