
"""SQLite connection management for the Milestone application.

Connections are opened only when requested, configured with safe defaults,
and always closed after the caller's transaction completes.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from os import PathLike
from pathlib import Path
from typing import Iterator


DEFAULT_TIMEOUT_SECONDS = 5.0
DEFAULT_BUSY_TIMEOUT_MS = 5_000


def get_database_path(
    database_path: str | PathLike[str] | None = None,
) -> str:
    """Return a normalized SQLite path.

    When no path is supplied, use the path from config.settings.
    The special SQLite path ':memory:' is preserved for isolated tests
    and temporary use.
    """
    if database_path is None:
        from config.settings import load_settings

        return str(load_settings().database_path)

    if isinstance(database_path, str) and database_path == ":memory:":
        return ":memory:"

    if not isinstance(database_path, (str, PathLike)):
        raise TypeError(
            "database_path must be a string, PathLike, or None"
        )

    raw_path = str(database_path).strip()

    if not raw_path:
        raise ValueError("database_path cannot be empty")

    if raw_path == ":memory:":
        return ":memory:"

    return str(Path(raw_path).expanduser().resolve())


@contextmanager
def get_connection(
    database_path: str | PathLike[str] | None = None,
) -> Iterator[sqlite3.Connection]:
    """Yield a configured SQLite connection and manage its transaction.

    Successful blocks are committed. Exceptions roll back the transaction
    and are re-raised. The connection is closed in all cases.

    Usage:
        with get_connection() as connection:
            connection.execute("SELECT 1")
    """
    resolved_path = get_database_path(database_path)

    if resolved_path != ":memory:":
        Path(resolved_path).parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    connection = sqlite3.connect(
        resolved_path,
        timeout=DEFAULT_TIMEOUT_SECONDS,
        detect_types=sqlite3.PARSE_DECLTYPES,
    )

    connection.row_factory = sqlite3.Row

    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute(
            f"PRAGMA busy_timeout = {DEFAULT_BUSY_TIMEOUT_MS}"
        )

        yield connection
        connection.commit()

    except BaseException:
        try:
            connection.rollback()
        except sqlite3.Error:
            pass
        raise

    finally:
        connection.close()


__all__ = [
    "DEFAULT_TIMEOUT_SECONDS",
    "DEFAULT_BUSY_TIMEOUT_MS",
    "get_database_path",
    "get_connection",
]
