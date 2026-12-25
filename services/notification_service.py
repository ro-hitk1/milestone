
"""In-app notification event services for Milestone.

This module creates supportive notification payloads and manages notification
preferences. It does not send browser push, email, or SMS notifications, and
does not persist notification history.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from os import PathLike
from typing import Literal
from uuid import uuid4

from database.models import UserSettings
from database.repositories import MilestoneRepository


NotificationEventType = Literal[
    "activity_completed",
    "milestone_earned",
    "circle_contribution",
    "weekly_goal_reached",
    "comeback",
]

DEFAULT_NOTIFICATIONS_ENABLED = True
DEFAULT_AI_HISTORY_ENABLED = False
DEFAULT_ACTIVITY_DURATION_MINUTES = 10
MAX_NOTIFICATION_LABEL_LENGTH = 100

_ALLOWED_EVENTS = frozenset(
    {
        "activity_completed",
        "milestone_earned",
        "circle_contribution",
        "weekly_goal_reached",
        "comeback",
    }
)


@dataclass(frozen=True, slots=True)
class Notification:
    """An in-app notification payload ready for a UI renderer."""

    id: str
    user_id: str
    event_type: NotificationEventType
    title: str
    message: str
    icon: str
    created_at: str


def _now_timestamp() -> str:
    """Return a timezone-aware UTC timestamp."""
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat(sep=" ")
    )


def _required_text(value: str, field_name: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")

    normalized = value.strip()

    if not normalized:
        raise ValueError(f"{field_name} cannot be empty")

    return normalized


def _notification_label(value: object, field_name: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")

    normalized = value.strip()

    if not normalized:
        raise ValueError(f"{field_name} cannot be empty")

    if len(normalized) > MAX_NOTIFICATION_LABEL_LENGTH:
        raise ValueError(
            f"{field_name} cannot exceed "
            f"{MAX_NOTIFICATION_LABEL_LENGTH} characters"
        )

    return normalized


def _positive_points(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("points must be an integer")

    if value <= 0:
        raise ValueError("points must be greater than zero")

    return value


class NotificationService:
    """Create in-app notification events and manage user preferences.

    Notifications are returned as temporary payloads. The Streamlit UI
    decides whether to display them using a toast, alert, or notification
    panel. This service does not send or store them.
    """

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

    def is_enabled(self, user_id: str) -> bool:
        """Return the user's notification preference.

        Users without a settings record receive the default preference.
        """
        normalized_user_id = _required_text(user_id, "user_id")

        if self.repository.get_user(normalized_user_id) is None:
            raise LookupError(
                f"User {normalized_user_id!r} does not exist"
            )

        settings = self.repository.get_user_settings(
            normalized_user_id
        )

        if settings is None:
            return DEFAULT_NOTIFICATIONS_ENABLED

        return settings.notifications_enabled

    def set_enabled(
        self,
        user_id: str,
        enabled: bool,
    ) -> UserSettings:
        """Save the notification preference without overwriting other settings."""
        normalized_user_id = _required_text(user_id, "user_id")

        if not isinstance(enabled, bool):
            raise TypeError("enabled must be a boolean")

        if self.repository.get_user(normalized_user_id) is None:
            raise LookupError(
                f"User {normalized_user_id!r} does not exist"
            )

        current = self.repository.get_user_settings(
            normalized_user_id
        )

        if current is None:
            updated = UserSettings(
                user_id=normalized_user_id,
                notifications_enabled=enabled,
                ai_history_enabled=DEFAULT_AI_HISTORY_ENABLED,
                preferred_activity_duration=(
                    DEFAULT_ACTIVITY_DURATION_MINUTES
                ),
                updated_at=_now_timestamp(),
            )
        else:
            updated = UserSettings(
                user_id=normalized_user_id,
                notifications_enabled=enabled,
                ai_history_enabled=current.ai_history_enabled,
                preferred_activity_duration=(
                    current.preferred_activity_duration
                ),
                updated_at=_now_timestamp(),
            )

        return self.repository.save_user_settings(updated)

    @staticmethod
    def _build_content(
        event_type: str,
        context: dict[str, object],
    ) -> tuple[str, str, str]:
        """Validate event context and return title, message, and icon."""
        if not isinstance(event_type, str):
            raise TypeError("event_type must be a string")

        normalized_event = event_type.strip().lower()

        if normalized_event not in _ALLOWED_EVENTS:
            available = ", ".join(sorted(_ALLOWED_EVENTS))
            raise ValueError(
                f"event_type must be one of: {available}"
            )

        if normalized_event == "activity_completed":
            activity_name = _notification_label(
                context.get("activity_name"),
                "activity_name",
            )
            points = _positive_points(context.get("points"))

            return (
                "Nice work!",
                f"{activity_name} completed. You earned "
                f"{points} Momentum Points.",
                "🎉",
            )

        if normalized_event == "milestone_earned":
            milestone_title = _notification_label(
                context.get("milestone_title"),
                "milestone_title",
            )

            return (
                "A new milestone!",
                f"You unlocked {milestone_title}. "
                "Take a moment to celebrate.",
                "🏅",
            )

        if normalized_event == "circle_contribution":
            circle_name = _notification_label(
                context.get("circle_name"),
                "circle_name",
            )
            points = _positive_points(context.get("points"))

            return (
                "Your circle moved forward",
                f"Your activity added {points} points "
                f"to {circle_name}.",
                "🤝",
            )

        if normalized_event == "weekly_goal_reached":
            return (
                "Weekly goal reached",
                "You reached your weekly goal. Take a moment "
                "to appreciate your effort.",
                "🌟",
            )

        return (
            "Welcome back",
            "A break does not erase your progress. "
            "Start with one small step, at your own pace.",
            "💚",
        )

    def notify(
        self,
        user_id: str,
        event_type: NotificationEventType,
        **context: object,
    ) -> Notification | None:
        """Build a notification when the user has enabled notifications.

        Returns None when notifications are disabled.
        """
        normalized_user_id = _required_text(user_id, "user_id")

        title, message, icon = self._build_content(
            event_type,
            context,
        )

        if not self.is_enabled(normalized_user_id):
            return None

        return Notification(
            id=str(uuid4()),
            user_id=normalized_user_id,
            event_type=event_type.strip().lower(),
            title=title,
            message=message,
            icon=icon,
            created_at=_now_timestamp(),
        )

    def activity_completed(
        self,
        user_id: str,
        *,
        activity_name: str,
        points: int,
    ) -> Notification | None:
        return self.notify(
            user_id,
            "activity_completed",
            activity_name=activity_name,
            points=points,
        )

    def milestone_earned(
        self,
        user_id: str,
        *,
        milestone_title: str,
    ) -> Notification | None:
        return self.notify(
            user_id,
            "milestone_earned",
            milestone_title=milestone_title,
        )

    def circle_contribution(
        self,
        user_id: str,
        *,
        circle_name: str,
        points: int,
    ) -> Notification | None:
        return self.notify(
            user_id,
            "circle_contribution",
            circle_name=circle_name,
            points=points,
        )

    def weekly_goal_reached(
        self,
        user_id: str,
    ) -> Notification | None:
        return self.notify(
            user_id,
            "weekly_goal_reached",
        )

    def welcome_back(
        self,
        user_id: str,
    ) -> Notification | None:
        return self.notify(
            user_id,
            "comeback",
        )


__all__ = [
    "NotificationEventType",
    "Notification",
    "DEFAULT_NOTIFICATIONS_ENABLED",
    "DEFAULT_AI_HISTORY_ENABLED",
    "DEFAULT_ACTIVITY_DURATION_MINUTES",
    "MAX_NOTIFICATION_LABEL_LENGTH",
    "NotificationService",
]
