
"""SQLite repositories for Milestone application data.

This module is the persistence boundary between application services and
SQLite. It uses parameterized SQL, typed model objects, and transactions.
"""

from __future__ import annotations

import sqlite3
from os import PathLike
from typing import Any, TypeVar

from database.connection import get_connection
from database.models import (
    AIConversation,
    Activity,
    ActivityLog,
    Circle,
    CircleLog,
    CircleMember,
    Goal,
    Milestone,
    PointsHistory,
    User,
    UserSettings,
)

ModelT = TypeVar("ModelT")


def _require_model(value: object, expected_type: type, field_name: str) -> None:
    if not isinstance(value, expected_type):
        raise TypeError(
            f"{field_name} must be a {expected_type.__name__} instance"
        )


def _required_text(value: str, field_name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")


def _validate_limit(limit: int) -> None:
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit must be an integer")
    if limit < 1:
        raise ValueError("limit must be greater than zero")


def _model(
    model_type: type[ModelT],
    row: sqlite3.Row | None,
) -> ModelT | None:
    if row is None:
        return None
    return model_type.from_row(row)  # type: ignore[attr-defined, no-any-return]


class MilestoneRepository:
    """Read and write Milestone records in a configured SQLite database.

    Call initialize_database from database.schema before using a new database.
    """

    def __init__(
        self,
        database_path: str | PathLike[str] | None = None,
    ) -> None:
        self.database_path = database_path

    def _connect(self):
        return get_connection(self.database_path)

    # ------------------------------------------------------------------
    # Users
    # ------------------------------------------------------------------

    def create_user(self, user: User) -> User:
        _require_model(user, User, "user")

        with self._connect() as db:
            db.execute(
                """INSERT INTO users
                   (id, display_name, experience_level, activity_interests,
                    weekly_activity_target, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    user.id,
                    user.display_name,
                    user.experience_level,
                    user.activity_interests,
                    user.weekly_activity_target,
                    user.created_at,
                    user.updated_at,
                ),
            )

            row = db.execute(
                "SELECT * FROM users WHERE id = ?",
                (user.id,),
            ).fetchone()

        result = _model(User, row)
        assert result is not None
        return result

    def get_user(self, user_id: str) -> User | None:
        _required_text(user_id, "user_id")

        with self._connect() as db:
            row = db.execute(
                "SELECT * FROM users WHERE id = ?",
                (user_id,),
            ).fetchone()

        return _model(User, row)

    def update_user_profile(self, user: User) -> User | None:
        """Update editable profile fields and return the refreshed user."""
        _require_model(user, User, "user")

        with self._connect() as db:
            cursor = db.execute(
                """UPDATE users
                   SET display_name = ?,
                       experience_level = ?,
                       activity_interests = ?,
                       weekly_activity_target = ?,
                       updated_at = CURRENT_TIMESTAMP
                   WHERE id = ?""",
                (
                    user.display_name,
                    user.experience_level,
                    user.activity_interests,
                    user.weekly_activity_target,
                    user.id,
                ),
            )

            if cursor.rowcount == 0:
                return None

            row = db.execute(
                "SELECT * FROM users WHERE id = ?",
                (user.id,),
            ).fetchone()

        return _model(User, row)

    # ------------------------------------------------------------------
    # Activities and activity history
    # ------------------------------------------------------------------

    def create_activity(self, activity: Activity) -> Activity:
        _require_model(activity, Activity, "activity")

        with self._connect() as db:
            db.execute(
                """INSERT INTO activities
                   (id, name, description, category, duration_minutes,
                    difficulty, base_points, is_active, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    activity.id,
                    activity.name,
                    activity.description,
                    activity.category,
                    activity.duration_minutes,
                    activity.difficulty,
                    activity.base_points,
                    int(activity.is_active),
                    activity.created_at,
                ),
            )

            row = db.execute(
                "SELECT * FROM activities WHERE id = ?",
                (activity.id,),
            ).fetchone()

        result = _model(Activity, row)
        assert result is not None
        return result

    def get_activity(self, activity_id: str) -> Activity | None:
        _required_text(activity_id, "activity_id")

        with self._connect() as db:
            row = db.execute(
                "SELECT * FROM activities WHERE id = ?",
                (activity_id,),
            ).fetchone()

        return _model(Activity, row)

    def list_activities(
        self,
        *,
        active_only: bool = True,
        category: str | None = None,
        difficulty: str | None = None,
    ) -> list[Activity]:
        if not isinstance(active_only, bool):
            raise TypeError("active_only must be a boolean")

        clauses: list[str] = []
        params: list[Any] = []

        if active_only:
            clauses.append("is_active = 1")

        if category is not None:
            if not isinstance(category, str):
                raise TypeError("category must be a string or None")
            if category.strip():
                clauses.append("category = ?")
                params.append(category.strip())

        if difficulty is not None:
            if not isinstance(difficulty, str):
                raise TypeError("difficulty must be a string or None")
            if difficulty.strip():
                clauses.append("difficulty = ?")
                params.append(difficulty.strip())

        where = " WHERE " + " AND ".join(clauses) if clauses else ""

        query = (
            "SELECT * FROM activities"
            f"{where} ORDER BY name COLLATE NOCASE"
        )

        with self._connect() as db:
            rows = db.execute(query, params).fetchall()

        return [Activity.from_row(row) for row in rows]

    def create_activity_log(
        self,
        activity_log: ActivityLog,
    ) -> ActivityLog:
        """Insert an activity record without changing the points ledger."""
        _require_model(activity_log, ActivityLog, "activity_log")

        with self._connect() as db:
            db.execute(
                """INSERT INTO activity_logs
                   (id, user_id, activity_id, activity_name_snapshot,
                    duration_minutes, points_earned, notes, completed_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    activity_log.id,
                    activity_log.user_id,
                    activity_log.activity_id,
                    activity_log.activity_name_snapshot,
                    activity_log.duration_minutes,
                    activity_log.points_earned,
                    activity_log.notes,
                    activity_log.completed_at,
                ),
            )

            row = db.execute(
                "SELECT * FROM activity_logs WHERE id = ?",
                (activity_log.id,),
            ).fetchone()

        result = _model(ActivityLog, row)
        assert result is not None
        return result

    def record_activity_with_points(
        self,
        activity_log: ActivityLog,
        *,
        points_entry_id: str,
        description: str = "Activity completed",
    ) -> ActivityLog:
        """Atomically insert an activity and its positive points entry."""
        _require_model(activity_log, ActivityLog, "activity_log")
        _required_text(points_entry_id, "points_entry_id")

        if not isinstance(description, str):
            raise TypeError("description must be a string")

        with self._connect() as db:
            db.execute(
                """INSERT INTO activity_logs
                   (id, user_id, activity_id, activity_name_snapshot,
                    duration_minutes, points_earned, notes, completed_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    activity_log.id,
                    activity_log.user_id,
                    activity_log.activity_id,
                    activity_log.activity_name_snapshot,
                    activity_log.duration_minutes,
                    activity_log.points_earned,
                    activity_log.notes,
                    activity_log.completed_at,
                ),
            )

            if activity_log.points_earned > 0:
                db.execute(
                    """INSERT INTO points_history
                       (id, user_id, activity_log_id, source,
                        points_delta, description, created_at)
                       VALUES (?, ?, ?, 'activity', ?, ?, ?)""",
                    (
                        points_entry_id,
                        activity_log.user_id,
                        activity_log.id,
                        activity_log.points_earned,
                        description,
                        activity_log.completed_at,
                    ),
                )

            row = db.execute(
                "SELECT * FROM activity_logs WHERE id = ?",
                (activity_log.id,),
            ).fetchone()

        result = _model(ActivityLog, row)
        assert result is not None
        return result

    def get_activity_log(self, log_id: str) -> ActivityLog | None:
        _required_text(log_id, "log_id")

        with self._connect() as db:
            row = db.execute(
                "SELECT * FROM activity_logs WHERE id = ?",
                (log_id,),
            ).fetchone()

        return _model(ActivityLog, row)

    def list_activity_logs(
        self,
        user_id: str,
        *,
        limit: int = 100,
        since: str | None = None,
    ) -> list[ActivityLog]:
        _required_text(user_id, "user_id")
        _validate_limit(limit)

        query = "SELECT * FROM activity_logs WHERE user_id = ?"
        params: list[Any] = [user_id]

        if since is not None:
            if not isinstance(since, str):
                raise TypeError("since must be a string or None")
            query += " AND completed_at >= ?"
            params.append(since)

        query += " ORDER BY completed_at DESC, rowid DESC LIMIT ?"
        params.append(limit)

        with self._connect() as db:
            rows = db.execute(query, params).fetchall()

        return [ActivityLog.from_row(row) for row in rows]

    # ------------------------------------------------------------------
    # Weekly goals
    # ------------------------------------------------------------------

    def upsert_goal(self, goal: Goal) -> Goal:
        _require_model(goal, Goal, "goal")

        with self._connect() as db:
            db.execute(
                """INSERT INTO goals
                   (id, user_id, week_start, target_activities,
                    target_minutes, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(user_id, week_start) DO UPDATE SET
                     target_activities = excluded.target_activities,
                     target_minutes = excluded.target_minutes,
                     updated_at = excluded.updated_at""",
                (
                    goal.id,
                    goal.user_id,
                    goal.week_start,
                    goal.target_activities,
                    goal.target_minutes,
                    goal.created_at,
                    goal.updated_at,
                ),
            )

            row = db.execute(
                """SELECT * FROM goals
                   WHERE user_id = ? AND week_start = ?""",
                (goal.user_id, goal.week_start),
            ).fetchone()

        result = _model(Goal, row)
        assert result is not None
        return result

    def get_goal(
        self,
        user_id: str,
        week_start: str,
    ) -> Goal | None:
        _required_text(user_id, "user_id")
        _required_text(week_start, "week_start")

        with self._connect() as db:
            row = db.execute(
                """SELECT * FROM goals
                   WHERE user_id = ? AND week_start = ?""",
                (user_id, week_start),
            ).fetchone()

        return _model(Goal, row)

    # ------------------------------------------------------------------
    # Momentum Circles
    # ------------------------------------------------------------------

    def create_circle(self, circle: Circle) -> Circle:
        _require_model(circle, Circle, "circle")

        with self._connect() as db:
            db.execute(
                """INSERT INTO circles
                   (id, name, description, invite_code,
                    weekly_points_target, created_by_user_id,
                    is_active, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    circle.id,
                    circle.name,
                    circle.description,
                    circle.invite_code,
                    circle.weekly_points_target,
                    circle.created_by_user_id,
                    int(circle.is_active),
                    circle.created_at,
                ),
            )

            row = db.execute(
                "SELECT * FROM circles WHERE id = ?",
                (circle.id,),
            ).fetchone()

        result = _model(Circle, row)
        assert result is not None
        return result

    def get_circle(self, circle_id: str) -> Circle | None:
        _required_text(circle_id, "circle_id")

        with self._connect() as db:
            row = db.execute(
                "SELECT * FROM circles WHERE id = ?",
                (circle_id,),
            ).fetchone()

        return _model(Circle, row)

    def get_circle_by_invite_code(
        self,
        invite_code: str,
    ) -> Circle | None:
        _required_text(invite_code, "invite_code")

        with self._connect() as db:
            row = db.execute(
                """SELECT * FROM circles
                   WHERE invite_code = ? AND is_active = 1""",
                (invite_code.strip(),),
            ).fetchone()

        return _model(Circle, row)

    def add_circle_member(
        self,
        member: CircleMember,
    ) -> CircleMember:
        _require_model(member, CircleMember, "member")

        with self._connect() as db:
            db.execute(
                """INSERT INTO circle_members
                   (circle_id, user_id, role, is_active, joined_at, left_at)
                   VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT(circle_id, user_id) DO UPDATE SET
                     role = excluded.role,
                     is_active = excluded.is_active,
                     joined_at = excluded.joined_at,
                     left_at = excluded.left_at""",
                (
                    member.circle_id,
                    member.user_id,
                    member.role,
                    int(member.is_active),
                    member.joined_at,
                    member.left_at,
                ),
            )

            row = db.execute(
                """SELECT * FROM circle_members
                   WHERE circle_id = ? AND user_id = ?""",
                (member.circle_id, member.user_id),
            ).fetchone()

        result = _model(CircleMember, row)
        assert result is not None
        return result

    def list_circle_members(
        self,
        circle_id: str,
        *,
        active_only: bool = True,
    ) -> list[CircleMember]:
        _required_text(circle_id, "circle_id")

        if not isinstance(active_only, bool):
            raise TypeError("active_only must be a boolean")

        query = "SELECT * FROM circle_members WHERE circle_id = ?"
        params: list[Any] = [circle_id]

        if active_only:
            query += " AND is_active = 1"

        query += " ORDER BY joined_at ASC"

        with self._connect() as db:
            rows = db.execute(query, params).fetchall()

        return [CircleMember.from_row(row) for row in rows]

    def record_circle_contribution(
        self,
        contribution: CircleLog,
    ) -> CircleLog:
        """Record points only for an active member of the specified circle."""
        _require_model(contribution, CircleLog, "contribution")

        with self._connect() as db:
            member = db.execute(
                """SELECT 1 FROM circle_members
                   WHERE circle_id = ? AND user_id = ? AND is_active = 1""",
                (contribution.circle_id, contribution.user_id),
            ).fetchone()

            if member is None:
                raise ValueError(
                    "User is not an active member of this circle"
                )

            if contribution.activity_log_id is not None:
                activity = db.execute(
                    """SELECT 1 FROM activity_logs
                       WHERE id = ? AND user_id = ?""",
                    (
                        contribution.activity_log_id,
                        contribution.user_id,
                    ),
                ).fetchone()

                if activity is None:
                    raise ValueError(
                        "Activity log does not belong to the contributing user"
                    )

            db.execute(
                """INSERT INTO circle_logs
                   (id, circle_id, user_id, activity_log_id,
                    points_contributed, contributed_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    contribution.id,
                    contribution.circle_id,
                    contribution.user_id,
                    contribution.activity_log_id,
                    contribution.points_contributed,
                    contribution.contributed_at,
                ),
            )

            row = db.execute(
                "SELECT * FROM circle_logs WHERE id = ?",
                (contribution.id,),
            ).fetchone()

        result = _model(CircleLog, row)
        assert result is not None
        return result

    def get_circle_progress(
        self,
        circle_id: str,
        *,
        since: str | None = None,
    ) -> dict[str, int] | None:
        """Return member count, contributed points, target, and progress.

        Without ``since``, all recorded contributions are counted. Supply a
        timestamp to scope the contribution total to a reporting period.
        """
        _required_text(circle_id, "circle_id")

        if since is not None and not isinstance(since, str):
            raise TypeError("since must be a string or None")

        with self._connect() as db:
            circle = db.execute(
                """SELECT weekly_points_target FROM circles
                   WHERE id = ?""",
                (circle_id,),
            ).fetchone()

            if circle is None:
                return None

            member_count = db.execute(
                """SELECT COUNT(*) FROM circle_members
                   WHERE circle_id = ? AND is_active = 1""",
                (circle_id,),
            ).fetchone()[0]

            if since is None:
                points = db.execute(
                    """SELECT COALESCE(SUM(points_contributed), 0)
                       FROM circle_logs WHERE circle_id = ?""",
                    (circle_id,),
                ).fetchone()[0]
            else:
                points = db.execute(
                    """SELECT COALESCE(SUM(points_contributed), 0)
                       FROM circle_logs
                       WHERE circle_id = ? AND contributed_at >= ?""",
                    (circle_id, since),
                ).fetchone()[0]

        target = int(circle[0])
        completed = int(points)

        return {
            "circle_id": circle_id,
            "member_count": int(member_count),
            "completed_points": completed,
            "weekly_target": target,
            "progress_percent": min(
                round(completed / target * 100),
                100,
            ),
        }

    # ------------------------------------------------------------------
    # Momentum Points
    # ------------------------------------------------------------------

    def add_points_entry(
        self,
        entry: PointsHistory,
    ) -> PointsHistory:
        _require_model(entry, PointsHistory, "entry")

        with self._connect() as db:
            db.execute(
                """INSERT INTO points_history
                   (id, user_id, activity_log_id, source, points_delta,
                    description, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    entry.id,
                    entry.user_id,
                    entry.activity_log_id,
                    entry.source,
                    entry.points_delta,
                    entry.description,
                    entry.created_at,
                ),
            )

            row = db.execute(
                "SELECT * FROM points_history WHERE id = ?",
                (entry.id,),
            ).fetchone()

        result = _model(PointsHistory, row)
        assert result is not None
        return result

    def get_points_balance(self, user_id: str) -> int:
        _required_text(user_id, "user_id")

        with self._connect() as db:
            value = db.execute(
                """SELECT COALESCE(SUM(points_delta), 0)
                   FROM points_history WHERE user_id = ?""",
                (user_id,),
            ).fetchone()[0]

        return int(value)

    def list_points_history(
        self,
        user_id: str,
        *,
        limit: int = 100,
    ) -> list[PointsHistory]:
        _required_text(user_id, "user_id")
        _validate_limit(limit)

        with self._connect() as db:
            rows = db.execute(
                """SELECT * FROM points_history
                   WHERE user_id = ?
                   ORDER BY created_at DESC, rowid DESC LIMIT ?""",
                (user_id, limit),
            ).fetchall()

        return [PointsHistory.from_row(row) for row in rows]

    # ------------------------------------------------------------------
    # Milestones
    # ------------------------------------------------------------------

    def award_milestone(self, milestone: Milestone) -> Milestone:
        """Award a milestone once per user and milestone key."""
        _require_model(milestone, Milestone, "milestone")

        with self._connect() as db:
            db.execute(
                """INSERT INTO milestones
                   (id, user_id, milestone_key, title, description, earned_at)
                   VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT(user_id, milestone_key) DO NOTHING""",
                (
                    milestone.id,
                    milestone.user_id,
                    milestone.milestone_key,
                    milestone.title,
                    milestone.description,
                    milestone.earned_at,
                ),
            )

            row = db.execute(
                """SELECT * FROM milestones
                   WHERE user_id = ? AND milestone_key = ?""",
                (milestone.user_id, milestone.milestone_key),
            ).fetchone()

        result = _model(Milestone, row)
        assert result is not None
        return result

    def list_milestones(self, user_id: str) -> list[Milestone]:
        _required_text(user_id, "user_id")

        with self._connect() as db:
            rows = db.execute(
                """SELECT * FROM milestones
                   WHERE user_id = ?
                   ORDER BY earned_at DESC, rowid DESC""",
                (user_id,),
            ).fetchall()

        return [Milestone.from_row(row) for row in rows]

    # ------------------------------------------------------------------
    # AI history: opt-in only
    # ------------------------------------------------------------------

    def save_ai_message(
        self,
        message: AIConversation,
    ) -> AIConversation | None:
        """Store a chat message only when AI history is enabled."""
        _require_model(message, AIConversation, "message")

        with self._connect() as db:
            settings = db.execute(
                """SELECT ai_history_enabled FROM user_settings
                   WHERE user_id = ?""",
                (message.user_id,),
            ).fetchone()

            if settings is None or int(settings[0]) != 1:
                return None

            db.execute(
                """INSERT INTO ai_conversations
                   (id, user_id, role, content, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    message.id,
                    message.user_id,
                    message.role,
                    message.content,
                    message.created_at,
                ),
            )

            row = db.execute(
                "SELECT * FROM ai_conversations WHERE id = ?",
                (message.id,),
            ).fetchone()

        return _model(AIConversation, row)

    def list_ai_messages(
        self,
        user_id: str,
        *,
        limit: int = 100,
    ) -> list[AIConversation]:
        _required_text(user_id, "user_id")
        _validate_limit(limit)

        with self._connect() as db:
            settings = db.execute(
                """SELECT ai_history_enabled FROM user_settings
                   WHERE user_id = ?""",
                (user_id,),
            ).fetchone()

            if settings is None or int(settings[0]) != 1:
                return []

            rows = db.execute(
                """SELECT * FROM ai_conversations
                   WHERE user_id = ?
                   ORDER BY created_at ASC, rowid ASC LIMIT ?""",
                (user_id, limit),
            ).fetchall()

        return [AIConversation.from_row(row) for row in rows]

    def clear_ai_history(self, user_id: str) -> int:
        """Delete stored AI messages for a user and return the deleted count."""
        _required_text(user_id, "user_id")

        with self._connect() as db:
            cursor = db.execute(
                "DELETE FROM ai_conversations WHERE user_id = ?",
                (user_id,),
            )
            return max(cursor.rowcount, 0)

    # ------------------------------------------------------------------
    # User settings
    # ------------------------------------------------------------------

    def get_user_settings(self, user_id: str) -> UserSettings | None:
        _required_text(user_id, "user_id")

        with self._connect() as db:
            row = db.execute(
                "SELECT * FROM user_settings WHERE user_id = ?",
                (user_id,),
            ).fetchone()

        return _model(UserSettings, row)

    def save_user_settings(
        self,
        settings: UserSettings,
    ) -> UserSettings:
        _require_model(settings, UserSettings, "settings")

        with self._connect() as db:
            db.execute(
                """INSERT INTO user_settings
                   (user_id, notifications_enabled, ai_history_enabled,
                    preferred_activity_duration, updated_at)
                   VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(user_id) DO UPDATE SET
                     notifications_enabled = excluded.notifications_enabled,
                     ai_history_enabled = excluded.ai_history_enabled,
                     preferred_activity_duration =
                         excluded.preferred_activity_duration,
                     updated_at = excluded.updated_at""",
                (
                    settings.user_id,
                    int(settings.notifications_enabled),
                    int(settings.ai_history_enabled),
                    settings.preferred_activity_duration,
                    settings.updated_at,
                ),
            )

            row = db.execute(
                "SELECT * FROM user_settings WHERE user_id = ?",
                (settings.user_id,),
            ).fetchone()

        result = _model(UserSettings, row)
        assert result is not None
        return result


Repository = MilestoneRepository

__all__ = ["MilestoneRepository", "Repository"]
