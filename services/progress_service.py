
"""Progress reporting services for the Milestone application.

All calculations are derived from persisted activity logs and goals.

Activity services currently write UTC timestamps. Weekly boundaries are
therefore calculated using UTC calendar dates.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta, timezone
from os import PathLike
from typing import Any

from database.repositories import MilestoneRepository


MAX_HISTORY_RECORDS = 100_000
DEFAULT_CALENDAR_DAYS = 30
MAX_CALENDAR_DAYS = 366
DEFAULT_HISTORY_WEEKS = 8
MAX_HISTORY_WEEKS = 52


@dataclass(frozen=True, slots=True)
class ProgressReport:
    """Calculated progress for one date range [start, end)."""

    user_id: str
    period_start: str
    period_end_exclusive: str
    completed_sessions: int
    total_minutes: int
    activity_points: int
    active_days: int
    target_activities: int
    target_minutes: int
    activity_completion_percent: float
    minutes_completion_percent: float | None

    @property
    def remaining_activities(self) -> int:
        return max(
            self.target_activities - self.completed_sessions,
            0,
        )

    @property
    def remaining_minutes(self) -> int:
        return max(
            self.target_minutes - self.total_minutes,
            0,
        )

    @property
    def activity_goal_reached(self) -> bool:
        return self.completed_sessions >= self.target_activities

    def to_dict(self) -> dict[str, Any]:
        """Convert the progress report into a presentation-friendly dictionary."""
        result = asdict(self)

        result.update(
            {
                "remaining_activities": self.remaining_activities,
                "remaining_minutes": self.remaining_minutes,
                "activity_goal_reached": self.activity_goal_reached,
            }
        )

        return result


def _validate_user_id(user_id: str) -> str:
    if not isinstance(user_id, str):
        raise TypeError("user_id must be a string")

    normalized = user_id.strip()

    if not normalized:
        raise ValueError("user_id cannot be empty")

    return normalized


def _coerce_date(
    value: date | str | None,
    field_name: str,
) -> date | None:
    """Convert an ISO date string into a date object."""
    if value is None:
        return None

    if isinstance(value, datetime):
        raise TypeError(
            f"{field_name} must be a date or ISO date string, not datetime"
        )

    if isinstance(value, date):
        return value

    if not isinstance(value, str):
        raise TypeError(
            f"{field_name} must be a date, ISO date string, or None"
        )

    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise ValueError(
            f"{field_name} must use YYYY-MM-DD format"
        ) from exc


def _activity_date(completed_at: str) -> date:
    """Extract the calendar date from a persisted ISO timestamp."""
    if not isinstance(completed_at, str) or not completed_at.strip():
        raise ValueError(
            "Activity completed_at must be a non-empty timestamp"
        )

    normalized = completed_at.strip().replace("Z", "+00:00")

    try:
        return datetime.fromisoformat(normalized).date()
    except ValueError:
        try:
            return date.fromisoformat(normalized)
        except ValueError as exc:
            raise ValueError(
                f"Invalid activity timestamp: {completed_at!r}"
            ) from exc


def _percentage(completed: int, target: int) -> float:
    """Calculate completion percentage, capped at 100%."""
    if target <= 0:
        return 0.0

    return round(
        min(completed / target * 100.0, 100.0),
        1,
    )


class ProgressService:
    """Calculate weekly, personal, and calendar progress from stored records."""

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
            repository,
            MilestoneRepository,
        ):
            raise TypeError(
                "repository must be a MilestoneRepository"
            )

        self.repository = (
            repository
            if repository is not None
            else MilestoneRepository(database_path)
        )

    def _get_user_and_logs(self, user_id: str):
        """Retrieve an existing user and their persisted activity history."""
        normalized_id = _validate_user_id(user_id)

        user = self.repository.get_user(normalized_id)

        if user is None:
            raise LookupError(
                f"User {normalized_id!r} does not exist"
            )

        logs = self.repository.list_activity_logs(
            normalized_id,
            limit=MAX_HISTORY_RECORDS,
        )

        return user, logs

    def get_weekly_progress(
        self,
        user_id: str,
        week_start: date | str | None = None,
    ) -> ProgressReport:
        """Calculate progress for one Monday-to-Monday UTC calendar week.

        The end boundary is exclusive. If no saved weekly goal exists,
        the user's configured weekly activity target is used.
        """
        user, logs = self._get_user_and_logs(user_id)

        start = _coerce_date(week_start, "week_start")

        if start is None:
            today_utc = datetime.now(timezone.utc).date()

            start = today_utc - timedelta(
                days=today_utc.weekday()
            )

        if start.weekday() != 0:
            raise ValueError("week_start must be a Monday")

        end = start + timedelta(days=7)

        goal = self.repository.get_goal(
            user.id,
            start.isoformat(),
        )

        target_activities = (
            goal.target_activities
            if goal is not None
            else user.weekly_activity_target
        )

        target_minutes = (
            goal.target_minutes
            if goal is not None
            else 0
        )

        period_logs = [
            log
            for log in logs
            if start <= _activity_date(log.completed_at) < end
        ]

        active_dates = {
            _activity_date(log.completed_at)
            for log in period_logs
        }

        total_minutes = sum(
            log.duration_minutes for log in period_logs
        )

        activity_points = sum(
            log.points_earned for log in period_logs
        )

        return ProgressReport(
            user_id=user.id,
            period_start=start.isoformat(),
            period_end_exclusive=end.isoformat(),
            completed_sessions=len(period_logs),
            total_minutes=total_minutes,
            activity_points=activity_points,
            active_days=len(active_dates),
            target_activities=target_activities,
            target_minutes=target_minutes,
            activity_completion_percent=_percentage(
                len(period_logs),
                target_activities,
            ),
            minutes_completion_percent=(
                _percentage(total_minutes, target_minutes)
                if target_minutes > 0
                else None
            ),
        )

    def get_personal_summary(
        self,
        user_id: str,
    ) -> dict[str, Any]:
        """Return all-time activity totals and the actual points-ledger balance."""
        user, logs = self._get_user_and_logs(user_id)

        active_dates = {
            _activity_date(log.completed_at)
            for log in logs
        }

        return {
            "user_id": user.id,
            "completed_sessions": len(logs),
            "total_minutes": sum(
                log.duration_minutes for log in logs
            ),
            "activity_points": sum(
                log.points_earned for log in logs
            ),
            "momentum_points_balance": (
                self.repository.get_points_balance(user.id)
            ),
            "active_days": len(active_dates),
            "most_recent_activity": (
                logs[0].completed_at if logs else None
            ),
        }

    def get_activity_calendar(
        self,
        user_id: str,
        *,
        days: int = DEFAULT_CALENDAR_DAYS,
        end_date: date | str | None = None,
    ) -> dict[str, int]:
        """Return a date-to-session-count map including zero-activity days."""
        if isinstance(days, bool) or not isinstance(days, int):
            raise TypeError("days must be an integer")

        if not 1 <= days <= MAX_CALENDAR_DAYS:
            raise ValueError(
                f"days must be between 1 and {MAX_CALENDAR_DAYS}"
            )

        _, logs = self._get_user_and_logs(user_id)

        end = (
            _coerce_date(end_date, "end_date")
            or datetime.now(timezone.utc).date()
        )

        start = end - timedelta(days=days - 1)

        counts: Counter[date] = Counter()

        for log in logs:
            activity_day = _activity_date(log.completed_at)

            if start <= activity_day <= end:
                counts[activity_day] += 1

        return {
            (start + timedelta(days=offset)).isoformat(): counts[
                start + timedelta(days=offset)
            ]
            for offset in range(days)
        }

    def get_weekly_history(
        self,
        user_id: str,
        *,
        weeks: int = DEFAULT_HISTORY_WEEKS,
        end_date: date | str | None = None,
    ) -> list[ProgressReport]:
        """Return weekly progress reports in chronological order."""
        if isinstance(weeks, bool) or not isinstance(weeks, int):
            raise TypeError("weeks must be an integer")

        if not 1 <= weeks <= MAX_HISTORY_WEEKS:
            raise ValueError(
                f"weeks must be between 1 and {MAX_HISTORY_WEEKS}"
            )

        anchor = (
            _coerce_date(end_date, "end_date")
            or datetime.now(timezone.utc).date()
        )

        current_week_start = anchor - timedelta(
            days=anchor.weekday()
        )

        first_week_start = current_week_start - timedelta(
            weeks=weeks - 1
        )

        return [
            self.get_weekly_progress(
                user_id,
                first_week_start + timedelta(weeks=offset),
            )
            for offset in range(weeks)
        ]


__all__ = [
    "MAX_HISTORY_RECORDS",
    "DEFAULT_CALENDAR_DAYS",
    "MAX_CALENDAR_DAYS",
    "DEFAULT_HISTORY_WEEKS",
    "MAX_HISTORY_WEEKS",
    "ProgressReport",
    "ProgressService",
]
