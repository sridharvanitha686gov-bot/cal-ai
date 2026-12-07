"""Production entry point (Waitress WSGI server).

    python serve.py

Loads ``.env``, starts the app with the production profile and serves it on
``HOST:PORT``. Run it behind an HTTPS reverse proxy you control (Caddy, Nginx
or IIS) and set ``TRUST_PROXY=1`` so client IPs, scheme and host are forwarded.

The development server (``python run.py``) must not be exposed to a network.
"""
from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

from waitress import serve  # noqa: E402  (after .env is loaded)

from app import create_app  # noqa: E402

app = create_app("production")


def main() -> None:
    host = app.config.get("HOST", "127.0.0.1")
    port = int(app.config.get("PORT", 5000))
    threads = int(os.environ.get("WAITRESS_THREADS", "8"))
    url_scheme = app.config.get("PREFERRED_URL_SCHEME", "https")
    trust_proxy = bool(app.config.get("TRUST_PROXY"))

    print(f"{app.config.get('APP_NAME')} listening on http://{host}:{port} "
          f"(proxy headers {'trusted' if trust_proxy else 'ignored'}, "
          f"public scheme {url_scheme})")
    serve(
        app,
        host=host,
        port=port,
        threads=threads,
        url_scheme=url_scheme,
        clear_untrusted_proxy_headers=not trust_proxy,
    )


if __name__ == "__main__":
    main()
