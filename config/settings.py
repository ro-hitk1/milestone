
"""Application settings and environment configuration for Milestone."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from .constants import (
    ENV_DATABASE_PATH,
    ENV_GROQ_API_KEY,
    ENV_GROQ_MODEL,
)


# ---------------------------------------------------------------------------
# Project defaults
# ---------------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_DATABASE_PATH = PROJECT_ROOT / "milestone.db"
DEFAULT_GROQ_MODEL = "llama-3.3-70b-versatile"

DEFAULT_AI_TIMEOUT_SECONDS = 30
DEFAULT_MAX_AI_RESPONSE_CHARS = 6000


# ---------------------------------------------------------------------------
# Environment loading
# ---------------------------------------------------------------------------

def _load_dotenv_file() -> None:
    """Load .env when python-dotenv is installed.

    Existing process environment variables take precedence.
    The application can still run if python-dotenv is unavailable.
    """
    try:
        from dotenv import load_dotenv
    except ImportError:
        return

    load_dotenv(
        dotenv_path=PROJECT_ROOT / ".env",
        override=False,
    )


def _parse_bool(
    value: str | None,
    default: bool = False,
) -> bool:
    """Convert common environment variable values into booleans."""
    if value is None:
        return default

    normalized = value.strip().lower()

    if normalized in {"1", "true", "yes", "on"}:
        return True

    if normalized in {"0", "false", "no", "off"}:
        return False

    return default


def _resolve_database_path(raw_path: str | None) -> Path:
    """Resolve the database path relative to the project root."""
    if raw_path is None or not raw_path.strip():
        return DEFAULT_DATABASE_PATH

    path = Path(raw_path.strip()).expanduser()

    if not path.is_absolute():
        path = PROJECT_ROOT / path

    return path.resolve()


# ---------------------------------------------------------------------------
# Settings model
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Settings:
    """Immutable runtime configuration for Milestone."""

    project_root: Path
    database_path: Path

    groq_api_key: str | None
    groq_model: str

    demo_mode: bool
    debug: bool

    ai_request_timeout_seconds: int
    max_ai_response_chars: int

    @property
    def is_ai_enabled(self) -> bool:
        """Check whether a Groq API key is configured."""
        return bool(self.groq_api_key)


# ---------------------------------------------------------------------------
# Settings loader
# ---------------------------------------------------------------------------

def load_settings(
    environ: Mapping[str, str] | None = None,
) -> Settings:
    """Build application settings from environment variables.

    Supplying an environment mapping makes configuration deterministic
    for testing and prevents the .env file from being loaded.
    """
    if environ is None:
        _load_dotenv_file()
        source: Mapping[str, str] = os.environ
    else:
        source = environ

    api_key = source.get(ENV_GROQ_API_KEY, "").strip() or None

    model = source.get(
        ENV_GROQ_MODEL,
        DEFAULT_GROQ_MODEL,
    ).strip()

    try:
        timeout = int(
            source.get(
                "MILESTONE_AI_TIMEOUT_SECONDS",
                str(DEFAULT_AI_TIMEOUT_SECONDS),
            )
        )
    except (TypeError, ValueError):
        timeout = DEFAULT_AI_TIMEOUT_SECONDS

    try:
        max_chars = int(
            source.get(
                "MILESTONE_MAX_AI_RESPONSE_CHARS",
                str(DEFAULT_MAX_AI_RESPONSE_CHARS),
            )
        )
    except (TypeError, ValueError):
        max_chars = DEFAULT_MAX_AI_RESPONSE_CHARS

    if timeout <= 0:
        timeout = DEFAULT_AI_TIMEOUT_SECONDS

    if max_chars <= 0:
        max_chars = DEFAULT_MAX_AI_RESPONSE_CHARS

    return Settings(
        project_root=PROJECT_ROOT,
        database_path=_resolve_database_path(
            source.get(ENV_DATABASE_PATH)
        ),
        groq_api_key=api_key,
        groq_model=model or DEFAULT_GROQ_MODEL,
        demo_mode=_parse_bool(
            source.get("MILESTONE_DEMO_MODE"),
            default=True,
        ),
        debug=_parse_bool(
            source.get("MILESTONE_DEBUG"),
            default=False,
        ),
        ai_request_timeout_seconds=timeout,
        max_ai_response_chars=max_chars,
    )


__all__ = [
    "Settings",
    "PROJECT_ROOT",
    "DEFAULT_DATABASE_PATH",
    "DEFAULT_GROQ_MODEL",
    "load_settings",
]
