"""Application configuration.

Values are read from environment variables (loaded from .env by run.py and
create_app). No secret is ever shipped to the frontend.
"""
from __future__ import annotations

import os
from datetime import timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def _bool(name: str, default: bool = False) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


class Config:
    """Base configuration shared by every environment."""

    APP_NAME = os.environ.get("APP_NAME", "CalAI")
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-key-change-me")
    PRODUCTION = False

    # Database ------------------------------------------------------------
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{(BASE_DIR / 'instance' / 'calai.db').as_posix()}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    # Sessions / security ------------------------------------------------
    # Login is disabled by default: the app opens directly and uses one local
    # owner. Set AUTO_LOGIN=0 to restore the legacy /setup and /login flow.
    AUTO_LOGIN = _bool("AUTO_LOGIN", True)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE", False)
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=_int("SESSION_LIFETIME_MINUTES", 720))
    WTF_CSRF_TIME_LIMIT = None
    MAX_CONTENT_LENGTH = _int("MAX_UPLOAD_MB", 8) * 1024 * 1024

    # Hosting ------------------------------------------------------------
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = _int("PORT", 5000)
    TRUST_PROXY = _bool("TRUST_PROXY", False)
    TRUSTED_HOSTS = [
        host.strip()
        for host in os.environ.get("TRUSTED_HOSTS", "").split(",")
        if host.strip()
    ] or None
    PREFERRED_URL_SCHEME = os.environ.get("PREFERRED_URL_SCHEME", "http")
    CONTENT_SECURITY_POLICY = os.environ.get(
        "CONTENT_SECURITY_POLICY",
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "img-src 'self' data: blob: https://media.licdn.com https://*.licdn.com; "
        "font-src 'self' data: https://cdn.jsdelivr.net; "
        "connect-src 'self'; object-src 'none'; base-uri 'self'; "
        "frame-ancestors 'none'; form-action 'self'",
    ).strip()

    # Privacy policy -----------------------------------------------------
    PRIVACY_OPERATOR_NAME = os.environ.get("PRIVACY_OPERATOR_NAME") or APP_NAME
    PRIVACY_CONTACT_EMAIL = os.environ.get("PRIVACY_CONTACT_EMAIL", "").strip()
    PRIVACY_JURISDICTION = os.environ.get("PRIVACY_JURISDICTION", "").strip()
    PRIVACY_LAST_UPDATED = os.environ.get("PRIVACY_LAST_UPDATED", "").strip()

    # Uploads -------------------------------------------------------------
    UPLOAD_DIR = BASE_DIR / "uploads"
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
    MAX_IMAGE_DIMENSION = 4096
    MAX_IMAGE_PIXELS = 36_000_000

    # Scheduler -----------------------------------------------------------
    SCHEDULER_ENABLED = _bool("SCHEDULER_ENABLED", True)
    SCHEDULER_TIMEZONE = os.environ.get("SCHEDULER_TIMEZONE", "Asia/Kolkata")
    SCHEDULER_JOBSTORE_URL = os.environ.get(
        "SCHEDULER_JOBSTORE_URL",
        f"sqlite:///{(BASE_DIR / 'instance' / 'scheduler.sqlite').as_posix()}",
    )

    # AI ------------------------------------------------------------------
    AI_PROVIDER = os.environ.get("AI_PROVIDER", "gemini").lower()
    GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
    OPENAI_BASE_URL = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1")
    AI_REQUEST_TIMEOUT = _int("AI_REQUEST_TIMEOUT", 90)

    # LinkedIn ------------------------------------------------------------
    LINKEDIN_CLIENT_ID = os.environ.get("LINKEDIN_CLIENT_ID", "")
    LINKEDIN_CLIENT_SECRET = os.environ.get("LINKEDIN_CLIENT_SECRET", "")
    LINKEDIN_REDIRECT_URI = os.environ.get(
        "LINKEDIN_REDIRECT_URI", "http://127.0.0.1:5000/linkedin/callback"
    )
    LINKEDIN_SCOPES = os.environ.get(
        "LINKEDIN_SCOPES", "openid profile email w_member_social"
    )
    LINKEDIN_API_VERSION = os.environ.get("LINKEDIN_API_VERSION", "202506")
    LINKEDIN_REQUEST_TIMEOUT = _int("LINKEDIN_REQUEST_TIMEOUT", 45)

    # Token encryption ----------------------------------------------------
    TOKEN_ENCRYPTION_KEY = os.environ.get("TOKEN_ENCRYPTION_KEY", "")

    @staticmethod
    def ensure_directories() -> None:
        (BASE_DIR / "instance").mkdir(exist_ok=True)
        (BASE_DIR / "uploads").mkdir(exist_ok=True)


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    PRODUCTION = True
    SESSION_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE", True)
    PREFERRED_URL_SCHEME = os.environ.get("PREFERRED_URL_SCHEME", "https")


class TestingConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SCHEDULER_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SECRET_KEY = "test-secret-key"
    UPLOAD_DIR = BASE_DIR / "instance" / "test-uploads"


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config(name: str | None = None):
    name = name or os.environ.get("FLASK_ENV", "development")
    return CONFIG_MAP.get(name, DevelopmentConfig)
