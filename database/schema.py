
"""SQLite schema definitions and initialization for Milestone."""

from __future__ import annotations

from os import PathLike

from database.connection import get_connection


# Increase this number when a future database migration is introduced.
SCHEMA_VERSION = 1


SCHEMA_STATEMENTS: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        display_name TEXT NOT NULL
            CHECK (length(trim(display_name)) > 0),
        experience_level TEXT NOT NULL DEFAULT 'beginner'
            CHECK (
                experience_level IN (
                    'beginner', 'intermediate', 'advanced'
                )
            ),
        activity_interests TEXT NOT NULL DEFAULT '[]',
        weekly_activity_target INTEGER NOT NULL DEFAULT 3
            CHECK (weekly_activity_target BETWEEN 1 AND 14),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS activities (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL CHECK (length(trim(name)) > 0),
        description TEXT NOT NULL DEFAULT '',
        category TEXT NOT NULL,
        duration_minutes INTEGER NOT NULL
            CHECK (duration_minutes > 0),
        difficulty TEXT NOT NULL DEFAULT 'beginner'
            CHECK (
                difficulty IN (
                    'beginner', 'intermediate', 'advanced'
                )
            ),
        base_points INTEGER NOT NULL DEFAULT 10
            CHECK (base_points >= 0),
        is_active INTEGER NOT NULL DEFAULT 1
            CHECK (is_active IN (0, 1)),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS activity_logs (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        activity_id TEXT,
        activity_name_snapshot TEXT NOT NULL
            CHECK (length(trim(activity_name_snapshot)) > 0),
        duration_minutes INTEGER NOT NULL
            CHECK (duration_minutes > 0),
        points_earned INTEGER NOT NULL DEFAULT 0
            CHECK (points_earned >= 0),
        notes TEXT NOT NULL DEFAULT '',
        completed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id)
            REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (activity_id)
            REFERENCES activities(id) ON DELETE SET NULL
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS goals (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        week_start TEXT NOT NULL
            CHECK (length(week_start) = 10),
        target_activities INTEGER NOT NULL DEFAULT 3
            CHECK (target_activities BETWEEN 1 AND 14),
        target_minutes INTEGER NOT NULL DEFAULT 0
            CHECK (target_minutes >= 0),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id)
            REFERENCES users(id) ON DELETE CASCADE,
        UNIQUE (user_id, week_start)
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS circles (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL CHECK (length(trim(name)) > 0),
        description TEXT NOT NULL DEFAULT '',
        invite_code TEXT NOT NULL UNIQUE
            CHECK (length(trim(invite_code)) > 0),
        weekly_points_target INTEGER NOT NULL DEFAULT 100
            CHECK (weekly_points_target > 0),
        created_by_user_id TEXT,
        is_active INTEGER NOT NULL DEFAULT 1
            CHECK (is_active IN (0, 1)),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (created_by_user_id)
            REFERENCES users(id) ON DELETE SET NULL
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS circle_members (
        circle_id TEXT NOT NULL,
        user_id TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'member'
            CHECK (role IN ('owner', 'member')),
        is_active INTEGER NOT NULL DEFAULT 1
            CHECK (is_active IN (0, 1)),
        joined_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        left_at TEXT,
        PRIMARY KEY (circle_id, user_id),
        FOREIGN KEY (circle_id)
            REFERENCES circles(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id)
            REFERENCES users(id) ON DELETE CASCADE
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS circle_logs (
        id TEXT PRIMARY KEY,
        circle_id TEXT NOT NULL,
        user_id TEXT NOT NULL,
        activity_log_id TEXT,
        points_contributed INTEGER NOT NULL
            CHECK (points_contributed > 0),
        contributed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (circle_id)
            REFERENCES circles(id) ON DELETE CASCADE,
        FOREIGN KEY (user_id)
            REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (activity_log_id)
            REFERENCES activity_logs(id) ON DELETE SET NULL,
        UNIQUE (circle_id, activity_log_id)
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS points_history (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        activity_log_id TEXT,
        source TEXT NOT NULL
            CHECK (
                source IN (
                    'activity', 'milestone', 'adjustment', 'bonus'
                )
            ),
        points_delta INTEGER NOT NULL
            CHECK (points_delta <> 0),
        description TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id)
            REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (activity_log_id)
            REFERENCES activity_logs(id) ON DELETE SET NULL
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS milestones (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        milestone_key TEXT NOT NULL
            CHECK (length(trim(milestone_key)) > 0),
        title TEXT NOT NULL
            CHECK (length(trim(title)) > 0),
        description TEXT NOT NULL DEFAULT '',
        earned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id)
            REFERENCES users(id) ON DELETE CASCADE,
        UNIQUE (user_id, milestone_key)
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS ai_conversations (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        role TEXT NOT NULL
            CHECK (role IN ('user', 'assistant')),
        content TEXT NOT NULL
            CHECK (length(trim(content)) > 0),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id)
            REFERENCES users(id) ON DELETE CASCADE
    )
    """,

    """
    CREATE TABLE IF NOT EXISTS user_settings (
        user_id TEXT PRIMARY KEY,
        notifications_enabled INTEGER NOT NULL DEFAULT 1
            CHECK (notifications_enabled IN (0, 1)),
        ai_history_enabled INTEGER NOT NULL DEFAULT 0
            CHECK (ai_history_enabled IN (0, 1)),
        preferred_activity_duration INTEGER NOT NULL DEFAULT 10
            CHECK (preferred_activity_duration BETWEEN 1 AND 180),
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id)
            REFERENCES users(id) ON DELETE CASCADE
    )
    """,

    # Performance indexes
    """
    CREATE INDEX IF NOT EXISTS idx_activity_logs_user_completed
    ON activity_logs(user_id, completed_at)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_activity_logs_activity
    ON activity_logs(activity_id)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_goals_user_week
    ON goals(user_id, week_start)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_circle_members_user_active
    ON circle_members(user_id, is_active)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_circle_logs_circle_date
    ON circle_logs(circle_id, contributed_at)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_circle_logs_user_date
    ON circle_logs(user_id, contributed_at)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_points_history_user_date
    ON points_history(user_id, created_at)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_milestones_user_earned
    ON milestones(user_id, earned_at)
    """,

    """
    CREATE INDEX IF NOT EXISTS idx_ai_conversations_user_date
    ON ai_conversations(user_id, created_at)
    """,
)


def get_schema_version(
    database_path: str | PathLike[str] | None = None,
) -> int:
    """Return the current SQLite schema version."""
    with get_connection(database_path) as connection:
        result = connection.execute(
            "PRAGMA user_version"
        ).fetchone()

        return int(result[0])


def initialize_database(
    database_path: str | PathLike[str] | None = None,
) -> None:
    """Create Milestone's database tables and indexes.

    Initialization is safe to run repeatedly. Existing records are
    preserved. A newer database schema is never overwritten by an
    older application version.
    """
    with get_connection(database_path) as connection:
        current_version = int(
            connection.execute(
                "PRAGMA user_version"
            ).fetchone()[0]
        )

        if current_version > SCHEMA_VERSION:
            raise RuntimeError(
                f"Database schema version {current_version} is newer "
                f"than the supported version {SCHEMA_VERSION}."
            )

        for statement in SCHEMA_STATEMENTS:
            connection.execute(statement)

        connection.execute(
            f"PRAGMA user_version = {SCHEMA_VERSION}"
        )


__all__ = [
    "SCHEMA_VERSION",
    "SCHEMA_STATEMENTS",
    "get_schema_version",
    "initialize_database",
]
