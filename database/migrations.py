
"""Versioned SQLite migrations for the Milestone application.

The initial schema (version 1) is created by database.schema.
This module manages subsequent, ordered schema changes.

The migration registry is empty until a future release introduces
a database change beyond the baseline schema.
"""

from __future__ import annotations

from dataclasses import dataclass
from os import PathLike
from typing import Iterable

from database.connection import get_connection
from database.schema import (
    SCHEMA_VERSION,
    get_schema_version,
    initialize_database,
)


@dataclass(frozen=True, slots=True)
class Migration:
    """One ordered database migration containing SQL statements."""

    version: int
    description: str
    statements: tuple[str, ...]

    def __post_init__(self) -> None:
        if isinstance(self.version, bool) or not isinstance(
            self.version, int
        ):
            raise TypeError("migration version must be an integer")

        if self.version <= 0:
            raise ValueError(
                "migration version must be greater than zero"
            )

        if (
            not isinstance(self.description, str)
            or not self.description.strip()
        ):
            raise ValueError("migration description cannot be empty")

        if not isinstance(self.statements, tuple):
            raise TypeError(
                "migration statements must be a tuple of SQL strings"
            )

        if not self.statements:
            raise ValueError(
                "migration must contain at least one SQL statement"
            )

        for statement in self.statements:
            if not isinstance(statement, str):
                raise TypeError(
                    "each migration statement must be a string"
                )

            if not statement.strip():
                raise ValueError(
                    "migration SQL statements cannot be empty"
                )


# Version 1 is the baseline schema created by database.schema.
# Add future migrations here in consecutive versions beginning with 2.
MIGRATIONS: tuple[Migration, ...] = ()


def _normalize_migrations(
    migrations: Iterable[Migration],
) -> tuple[Migration, ...]:
    """Validate and order the supplied migration definitions."""

    if isinstance(migrations, (str, bytes)):
        raise TypeError(
            "migrations must be an iterable of Migration objects"
        )

    items = tuple(migrations)

    if any(not isinstance(item, Migration) for item in items):
        raise TypeError(
            "every migration must be a Migration instance"
        )

    ordered = tuple(
        sorted(items, key=lambda item: item.version)
    )

    versions = [item.version for item in ordered]

    if len(versions) != len(set(versions)):
        raise ValueError(
            "migration versions must be unique"
        )

    expected = list(
        range(
            SCHEMA_VERSION + 1,
            SCHEMA_VERSION + 1 + len(versions),
        )
    )

    if versions != expected:
        raise ValueError(
            "migration versions must be consecutive, "
            f"starting at {SCHEMA_VERSION + 1}"
        )

    return ordered


def get_pending_migrations(
    database_path: str | PathLike[str] | None = None,
    *,
    migrations: Iterable[Migration] = MIGRATIONS,
) -> tuple[Migration, ...]:
    """Return unapplied migrations for an initialized database."""

    ordered = _normalize_migrations(migrations)

    current_version = get_schema_version(database_path)

    if current_version < SCHEMA_VERSION:
        raise RuntimeError(
            "The baseline schema is not initialized. "
            "Call apply_migrations first."
        )

    maximum_supported = (
        ordered[-1].version if ordered else SCHEMA_VERSION
    )

    if current_version > maximum_supported:
        raise RuntimeError(
            f"Database version {current_version} is newer than "
            f"the available migration set ({maximum_supported})."
        )

    return tuple(
        migration
        for migration in ordered
        if migration.version > current_version
    )


def apply_migrations(
    database_path: str | PathLike[str] | None = None,
    *,
    migrations: Iterable[Migration] = MIGRATIONS,
) -> tuple[int, ...]:
    """Initialize the baseline schema, then apply pending migrations.

    Every migration batch is transactional. If any SQL statement fails,
    its changes are rolled back and the exception is re-raised.

    Returns:
        A tuple containing the migration versions applied.
    """

    ordered = _normalize_migrations(migrations)

    current_version = get_schema_version(database_path)

    # A new SQLite database starts with user_version 0.
    if current_version == 0:
        initialize_database(database_path)
        current_version = get_schema_version(database_path)

    if current_version < SCHEMA_VERSION:
        raise RuntimeError(
            f"Database version {current_version} is older than "
            f"the supported baseline version {SCHEMA_VERSION}."
        )

    maximum_supported = (
        ordered[-1].version if ordered else SCHEMA_VERSION
    )

    if current_version > maximum_supported:
        raise RuntimeError(
            f"Database version {current_version} is newer than "
            f"the available migration set ({maximum_supported})."
        )

    pending = tuple(
        migration
        for migration in ordered
        if migration.version > current_version
    )

    if not pending:
        return ()

    applied: list[int] = []

    with get_connection(database_path) as connection:
        actual_version = int(
            connection.execute(
                "PRAGMA user_version"
            ).fetchone()[0]
        )

        if actual_version != current_version:
            raise RuntimeError(
                "Database schema changed while migrations "
                "were being prepared."
            )

        # Acquire a write reservation before applying schema changes.
        connection.execute("BEGIN IMMEDIATE")

        for migration in pending:
            for statement in migration.statements:
                connection.execute(statement)

            connection.execute(
                f"PRAGMA user_version = {migration.version}"
            )

            applied.append(migration.version)

    return tuple(applied)


__all__ = [
    "Migration",
    "MIGRATIONS",
    "get_pending_migrations",
    "apply_migrations",
]
