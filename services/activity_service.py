
"""Activity catalog and completion services for Milestone.

This module validates activity requests and delegates all persistence to
MilestoneRepository. Completed activity records and earned points are written
atomically by the repository.
"""

from __future__ import annotations

from datetime import datetime, timezone
from os import PathLike
from uuid import uuid4

from database.models import Activity, ActivityLog
from database.repositories import MilestoneRepository


MAX_ACTIVITY_DURATION_MINUTES = 180
MAX_ACTIVITY_NOTES_LENGTH = 500
DEFAULT_HISTORY_LIMIT = 100
SUMMARY_HISTORY_LIMIT = 10_000

_ALLOWED_DIFFICULTIES = frozenset(
    {"beginner", "intermediate", "advanced"}
)


def _now_timestamp() -> str:
    """Return a timezone-aware UTC timestamp with second precision."""
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat(sep=" ")
    )


def _required_text(value: str, field_name: str) -> None:
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")
    if not value.strip():
        raise ValueError(f"{field_name} cannot be empty")


def _validate_duration(duration_minutes: int) -> int:
    if isinstance(duration_minutes, bool) or not isinstance(
        duration_minutes, int
    ):
        raise TypeError("duration_minutes must be an integer")

    if not 1 <= duration_minutes <= MAX_ACTIVITY_DURATION_MINUTES:
        raise ValueError(
            f"duration_minutes must be between 1 and "
            f"{MAX_ACTIVITY_DURATION_MINUTES}"
        )

    return duration_minutes


def _validate_limit(limit: int) -> int:
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit must be an integer")

    if not 1 <= limit <= SUMMARY_HISTORY_LIMIT:
        raise ValueError(
            f"limit must be between 1 and {SUMMARY_HISTORY_LIMIT}"
        )

    return limit


class ActivityService:
    """Coordinate activity discovery, completion, and history."""

    def __init__(
        self,
        repository: MilestoneRepository | None = None,
        *,
        database_path: str | PathLike[str] | None = None,
    ) -> None:
        if repository is not None and database_path is not None:
            raise ValueError(
                "Pass either repository or database_path, not both"
            )

        if repository is not None and not isinstance(
            repository, MilestoneRepository
        ):
            raise TypeError(
                "repository must be a MilestoneRepository"
            )

        self.repository = (
            repository
            if repository is not None
            else MilestoneRepository(database_path)
        )

    def list_activities(
        self,
        *,
        active_only: bool = True,
        category: str | None = None,
        difficulty: str | None = None,
    ) -> list[Activity]:
        """Return activities, optionally filtered by category and difficulty."""
        if not isinstance(active_only, bool):
            raise TypeError("active_only must be a boolean")

        if category is not None:
            if not isinstance(category, str):
                raise TypeError("category must be a string or None")
            category = category.strip() or None

        if difficulty is not None:
            if not isinstance(difficulty, str):
                raise TypeError("difficulty must be a string or None")

            difficulty = difficulty.strip().lower() or None

            if (
                difficulty is not None
                and difficulty not in _ALLOWED_DIFFICULTIES
            ):
                raise ValueError(
                    "difficulty must be beginner, intermediate, or advanced"
                )

        return self.repository.list_activities(
            active_only=active_only,
            category=category,
            difficulty=difficulty,
        )

    def get_activity(self, activity_id: str) -> Activity | None:
        """Return one activity by ID, including inactive catalog entries."""
        _required_text(activity_id, "activity_id")
        return self.repository.get_activity(activity_id.strip())

    def complete_activity(
        self,
        user_id: str,
        activity_id: str,
        *,
        duration_minutes: int | None = None,
        notes: str = "",
        completion_id: str | None = None,
    ) -> ActivityLog:
        """Record a completed catalog activity and award its defined points.

        completion_id is an optional idempotency key. Reusing it for the
        same user and activity returns the existing log without awarding
        points again. Reusing it for a different activity or user is rejected.
        """
        _required_text(user_id, "user_id")
        _required_text(activity_id, "activity_id")

        normalized_user_id = user_id.strip()
        normalized_activity_id = activity_id.strip()

        if not isinstance(notes, str):
            raise TypeError("notes must be a string")

        normalized_notes = notes.strip()

        if len(normalized_notes) > MAX_ACTIVITY_NOTES_LENGTH:
            raise ValueError(
                f"notes cannot exceed {MAX_ACTIVITY_NOTES_LENGTH} characters"
            )

        if completion_id is not None:
            _required_text(completion_id, "completion_id")

            normalized_completion_id = completion_id.strip()

            existing_log = self.repository.get_activity_log(
                normalized_completion_id
            )

            if existing_log is not None:
                if (
                    existing_log.user_id == normalized_user_id
                    and existing_log.activity_id == normalized_activity_id
                ):
                    return existing_log

                raise ValueError(
                    "completion_id has already been used for another activity"
                )
        else:
            normalized_completion_id = str(uuid4())

        user = self.repository.get_user(normalized_user_id)

        if user is None:
            raise LookupError(
                f"User {normalized_user_id!r} does not exist"
            )

        activity = self.repository.get_activity(normalized_activity_id)

        if activity is None:
            raise LookupError(
                f"Activity {normalized_activity_id!r} does not exist"
            )

        if not activity.is_active:
            raise ValueError("This activity is currently unavailable")

        actual_duration = (
            activity.duration_minutes
            if duration_minutes is None
            else _validate_duration(duration_minutes)
        )

        completed_at = _now_timestamp()

        activity_log = ActivityLog(
            id=normalized_completion_id,
            user_id=user.id,
            activity_id=activity.id,
            activity_name_snapshot=activity.name,
            duration_minutes=actual_duration,
            points_earned=activity.base_points,
            notes=normalized_notes,
            completed_at=completed_at,
        )

        return self.repository.record_activity_with_points(
            activity_log,
            points_entry_id=f"points-{normalized_completion_id}",
            description=f"Completed activity: {activity.name}",
        )

    def list_history(
        self,
        user_id: str,
        *,
        limit: int = DEFAULT_HISTORY_LIMIT,
        since: str | None = None,
    ) -> list[ActivityLog]:
        """Return the user's activity history, newest first."""
        _required_text(user_id, "user_id")
        _validate_limit(limit)

        if since is not None:
            _required_text(since, "since")

        normalized_user_id = user_id.strip()

        if self.repository.get_user(normalized_user_id) is None:
            raise LookupError(
                f"User {normalized_user_id!r} does not exist"
            )

        return self.repository.list_activity_logs(
            normalized_user_id,
            limit=limit,
            since=since,
        )

    def get_activity_summary(
        self,
        user_id: str,
        *,
        since: str | None = None,
    ) -> dict[str, int | str | None]:
        """Calculate activity totals from persisted activity records."""
        logs = self.list_history(
            user_id,
            limit=SUMMARY_HISTORY_LIMIT,
            since=since,
        )

        active_days = {
            log.completed_at[:10]
            for log in logs
            if isinstance(log.completed_at, str)
            and len(log.completed_at) >= 10
        }

        return {
            "completed_sessions": len(logs),
            "total_minutes": sum(
                log.duration_minutes for log in logs
            ),
            "activity_points": sum(
                log.points_earned for log in logs
            ),
            "active_days": len(active_days),
            "most_recent_activity": (
                logs[0].completed_at if logs else None
            ),
        }


__all__ = [
    "MAX_ACTIVITY_DURATION_MINUTES",
    "MAX_ACTIVITY_NOTES_LENGTH",
    "DEFAULT_HISTORY_LIMIT",
    "ActivityService",
]
