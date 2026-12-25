
"""User profile and preference services for Milestone.

This module coordinates user operations through the database repository.
It contains no SQL and no Streamlit UI code.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from os import PathLike
from typing import Sequence
from uuid import uuid4

from database.models import User, UserSettings
from database.repositories import MilestoneRepository


DEFAULT_EXPERIENCE_LEVEL = "beginner"
DEFAULT_WEEKLY_ACTIVITY_TARGET = 3
DEFAULT_ACTIVITY_DURATION_MINUTES = 10
DEFAULT_NOTIFICATIONS_ENABLED = True
DEFAULT_AI_HISTORY_ENABLED = False

_ALLOWED_EXPERIENCE_LEVELS = frozenset(
    {"beginner", "intermediate", "advanced"}
)


def _now_timestamp() -> str:
    """Return a timezone-aware UTC timestamp."""
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat(sep=" ")
    )


def _validate_user_id(user_id: str) -> None:
    """Validate a user identifier."""
    if not isinstance(user_id, str):
        raise TypeError("user_id must be a string")

    if not user_id.strip():
        raise ValueError("user_id cannot be empty")


def _normalize_display_name(display_name: str) -> str:
    """Normalize and validate a user's display name."""
    if not isinstance(display_name, str):
        raise TypeError("display_name must be a string")

    normalized = display_name.strip()

    if not normalized:
        raise ValueError("display_name cannot be empty")

    if len(normalized) > 60:
        raise ValueError("display_name cannot exceed 60 characters")

    return normalized


def _normalize_experience_level(level: str) -> str:
    """Validate the selected fitness experience level."""
    if not isinstance(level, str):
        raise TypeError("experience_level must be a string")

    normalized = level.strip().lower()

    if normalized not in _ALLOWED_EXPERIENCE_LEVELS:
        allowed = ", ".join(sorted(_ALLOWED_EXPERIENCE_LEVELS))
        raise ValueError(
            f"experience_level must be one of: {allowed}"
        )

    return normalized


def _normalize_interests(interests: Sequence[str]) -> str:
    """Validate, deduplicate, and serialize activity interests as JSON."""
    if isinstance(interests, (str, bytes)):
        raise TypeError(
            "activity_interests must be a sequence of strings"
        )

    if not isinstance(interests, Sequence):
        raise TypeError(
            "activity_interests must be a sequence of strings"
        )

    normalized: list[str] = []
    seen: set[str] = set()

    for item in interests:
        if not isinstance(item, str):
            raise TypeError(
                "each activity interest must be a string"
            )

        value = item.strip()

        if not value:
            continue

        if len(value) > 40:
            raise ValueError(
                "each activity interest must be 40 characters or fewer"
            )

        key = value.casefold()

        if key not in seen:
            normalized.append(value)
            seen.add(key)

    if len(normalized) > 20:
        raise ValueError(
            "no more than 20 activity interests may be selected"
        )

    return json.dumps(normalized, ensure_ascii=False)


def _validate_weekly_target(target: int) -> int:
    """Validate a weekly activity target."""
    if isinstance(target, bool) or not isinstance(target, int):
        raise TypeError(
            "weekly_activity_target must be an integer"
        )

    if not 1 <= target <= 14:
        raise ValueError(
            "weekly_activity_target must be between 1 and 14"
        )

    return target


class UserService:
    """Coordinate user profile and preference operations."""

    def __init__(
        self,
        repository: MilestoneRepository | None = None,
        *,
        database_path: str | PathLike[str] | None = None,
    ) -> None:
        """Initialize the service with a repository or database path."""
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

    def create_user(
        self,
        display_name: str,
        *,
        experience_level: str = DEFAULT_EXPERIENCE_LEVEL,
        activity_interests: Sequence[str] = (),
        weekly_activity_target: int = DEFAULT_WEEKLY_ACTIVITY_TARGET,
        user_id: str | None = None,
    ) -> User:
        """Create a user and safe default preferences.

        AI conversation history is disabled for every newly created user.
        """
        normalized_name = _normalize_display_name(display_name)
        normalized_level = _normalize_experience_level(
            experience_level
        )
        normalized_interests = _normalize_interests(
            activity_interests
        )
        normalized_target = _validate_weekly_target(
            weekly_activity_target
        )

        if user_id is None:
            user_id = str(uuid4())
        else:
            _validate_user_id(user_id)

        now = _now_timestamp()

        user = User(
            id=user_id,
            display_name=normalized_name,
            experience_level=normalized_level,
            activity_interests=normalized_interests,
            weekly_activity_target=normalized_target,
            created_at=now,
            updated_at=now,
        )

        created_user = self.repository.create_user(user)

        # AI history is opt-in, never enabled by default.
        self.repository.save_user_settings(
            UserSettings(
                user_id=created_user.id,
                notifications_enabled=DEFAULT_NOTIFICATIONS_ENABLED,
                ai_history_enabled=DEFAULT_AI_HISTORY_ENABLED,
                preferred_activity_duration=(
                    DEFAULT_ACTIVITY_DURATION_MINUTES
                ),
                updated_at=now,
            )
        )

        return created_user

    def get_user(self, user_id: str) -> User | None:
        """Retrieve a profile, returning None if the user does not exist."""
        _validate_user_id(user_id)
        return self.repository.get_user(user_id)

    def update_profile(
        self,
        user_id: str,
        *,
        display_name: str | None = None,
        experience_level: str | None = None,
        activity_interests: Sequence[str] | None = None,
        weekly_activity_target: int | None = None,
    ) -> User | None:
        """Update supplied profile fields while preserving omitted fields."""
        _validate_user_id(user_id)

        existing = self.repository.get_user(user_id)

        if existing is None:
            return None

        updated_name = (
            existing.display_name
            if display_name is None
            else _normalize_display_name(display_name)
        )

        updated_level = (
            existing.experience_level
            if experience_level is None
            else _normalize_experience_level(experience_level)
        )

        updated_interests = (
            existing.activity_interests
            if activity_interests is None
            else _normalize_interests(activity_interests)
        )

        updated_target = (
            existing.weekly_activity_target
            if weekly_activity_target is None
            else _validate_weekly_target(weekly_activity_target)
        )

        updated_user = User(
            id=existing.id,
            display_name=updated_name,
            experience_level=updated_level,
            activity_interests=updated_interests,
            weekly_activity_target=updated_target,
            created_at=existing.created_at,
            updated_at=_now_timestamp(),
        )

        return self.repository.update_user_profile(updated_user)

    def get_activity_interests(
        self,
        user_id: str,
    ) -> tuple[str, ...]:
        """Return saved interests as an immutable tuple."""
        user = self.get_user(user_id)

        if user is None:
            raise LookupError(
                f"User {user_id!r} does not exist"
            )

        try:
            interests = json.loads(user.activity_interests)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Stored activity interests are invalid JSON"
            ) from exc

        if not isinstance(interests, list) or not all(
            isinstance(item, str) for item in interests
        ):
            raise ValueError(
                "Stored activity interests must be a list of strings"
            )

        return tuple(interests)

    def ensure_user_settings(
        self,
        user_id: str,
    ) -> UserSettings:
        """Retrieve existing settings or create defaults for an existing user."""
        _validate_user_id(user_id)

        settings = self.repository.get_user_settings(user_id)

        if settings is not None:
            return settings

        if self.repository.get_user(user_id) is None:
            raise LookupError(
                f"User {user_id!r} does not exist"
            )

        defaults = UserSettings(
            user_id=user_id,
            notifications_enabled=DEFAULT_NOTIFICATIONS_ENABLED,
            ai_history_enabled=DEFAULT_AI_HISTORY_ENABLED,
            preferred_activity_duration=(
                DEFAULT_ACTIVITY_DURATION_MINUTES
            ),
            updated_at=_now_timestamp(),
        )

        return self.repository.save_user_settings(defaults)

    def update_settings(
        self,
        user_id: str,
        *,
        notifications_enabled: bool | None = None,
        ai_history_enabled: bool | None = None,
        preferred_activity_duration: int | None = None,
    ) -> UserSettings:
        """Update selected preferences without overwriting other settings."""
        for value, field_name in (
            (notifications_enabled, "notifications_enabled"),
            (ai_history_enabled, "ai_history_enabled"),
        ):
            if value is not None and not isinstance(value, bool):
                raise TypeError(
                    f"{field_name} must be a boolean"
                )

        if (
            preferred_activity_duration is not None
            and (
                isinstance(preferred_activity_duration, bool)
                or not isinstance(preferred_activity_duration, int)
            )
        ):
            raise TypeError(
                "preferred_activity_duration must be an integer"
            )

        if preferred_activity_duration is not None:
            if not 1 <= preferred_activity_duration <= 180:
                raise ValueError(
                    "preferred_activity_duration must be between 1 and 180"
                )

        current = self.ensure_user_settings(user_id)

        duration = (
            current.preferred_activity_duration
            if preferred_activity_duration is None
            else preferred_activity_duration
        )

        updated = UserSettings(
            user_id=user_id,
            notifications_enabled=(
                current.notifications_enabled
                if notifications_enabled is None
                else notifications_enabled
            ),
            ai_history_enabled=(
                current.ai_history_enabled
                if ai_history_enabled is None
                else ai_history_enabled
            ),
            preferred_activity_duration=duration,
            updated_at=_now_timestamp(),
        )

        return self.repository.save_user_settings(updated)

    def set_ai_history_enabled(
        self,
        user_id: str,
        enabled: bool,
    ) -> UserSettings:
        """Manage AI history consent and delete stored history when disabled."""
        if not isinstance(enabled, bool):
            raise TypeError("enabled must be a boolean")

        updated = self.update_settings(
            user_id,
            ai_history_enabled=enabled,
        )

        if not enabled:
            self.repository.clear_ai_history(user_id)

        return updated

    def set_notifications_enabled(
        self,
        user_id: str,
        enabled: bool,
    ) -> UserSettings:
        """Enable or disable notification preferences."""
        if not isinstance(enabled, bool):
            raise TypeError("enabled must be a boolean")

        return self.update_settings(
            user_id,
            notifications_enabled=enabled,
        )


__all__ = [
    "DEFAULT_EXPERIENCE_LEVEL",
    "DEFAULT_WEEKLY_ACTIVITY_TARGET",
    "DEFAULT_ACTIVITY_DURATION_MINUTES",
    "DEFAULT_NOTIFICATIONS_ENABLED",
    "DEFAULT_AI_HISTORY_ENABLED",
    "UserService",
]
