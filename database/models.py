
"""Typed data models for the Milestone SQLite database.

Each model represents one persisted database record. The ``from_row``
constructors accept dictionaries, mapping objects, and ``sqlite3.Row`` values.
Database access and persistence belong to the repository layer.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict, dataclass, is_dataclass
from typing import Any, Literal, Mapping, TypeAlias


Row: TypeAlias = Mapping[str, Any] | sqlite3.Row
ExperienceLevel: TypeAlias = Literal["beginner", "intermediate", "advanced"]
ActivityDifficulty: TypeAlias = Literal["beginner", "intermediate", "advanced"]
CircleRole: TypeAlias = Literal["owner", "member"]
PointSource: TypeAlias = Literal["activity", "milestone", "adjustment", "bonus"]
ConversationRole: TypeAlias = Literal["user", "assistant"]


def _read(row: Row, field: str) -> Any:
    """Read a required column from a mapping or SQLite row."""
    try:
        return row[field]
    except (KeyError, IndexError) as exc:
        raise ValueError(
            f"Database row is missing required column: {field}"
        ) from exc


def _text(
    value: Any,
    field: str,
    *,
    allow_empty: bool = False,
) -> str:
    """Validate a string field."""
    if not isinstance(value, str):
        raise TypeError(f"{field} must be a string")
    if not allow_empty and not value.strip():
        raise ValueError(f"{field} cannot be empty")
    return value


def _optional_text(value: Any, field: str) -> str | None:
    if value is None:
        return None
    return _text(value, field, allow_empty=True)


def _integer(value: Any, field: str, *, minimum: int = 0) -> int:
    """Validate an integer without accepting bool or silently coercing floats."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{field} must be an integer")
    if value < minimum:
        raise ValueError(f"{field} must be at least {minimum}")
    return value


def _boolean(value: Any, field: str) -> bool:
    """Accept Python bool or SQLite's integer representation 0/1."""
    if isinstance(value, bool):
        return value
    if isinstance(value, int) and value in (0, 1):
        return bool(value)
    raise TypeError(f"{field} must be a boolean or SQLite 0/1 value")


def _choice(value: Any, field: str, choices: tuple[str, ...]) -> str:
    text = _text(value, field)
    if text not in choices:
        raise ValueError(
            f"{field} must be one of: {', '.join(choices)}"
        )
    return text


def _timestamp(value: Any, field: str) -> str:
    """Validate a non-empty timestamp string without assuming its timezone."""
    return _text(value, field)


@dataclass(frozen=True, slots=True)
class User:
    id: str
    display_name: str
    experience_level: ExperienceLevel
    activity_interests: str
    weekly_activity_target: int
    created_at: str
    updated_at: str

    def __post_init__(self) -> None:
        _text(self.id, "id")
        _text(self.display_name, "display_name")
        _choice(
            self.experience_level,
            "experience_level",
            ("beginner", "intermediate", "advanced"),
        )
        interests = _text(
            self.activity_interests,
            "activity_interests",
            allow_empty=True,
        )
        try:
            decoded = json.loads(interests)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "activity_interests must contain valid JSON"
            ) from exc

        if not isinstance(decoded, list) or not all(
            isinstance(item, str) for item in decoded
        ):
            raise ValueError(
                "activity_interests must be a JSON array of strings"
            )

        _integer(
            self.weekly_activity_target,
            "weekly_activity_target",
            minimum=1,
        )
        if self.weekly_activity_target > 14:
            raise ValueError(
                "weekly_activity_target cannot exceed 14"
            )

        _timestamp(self.created_at, "created_at")
        _timestamp(self.updated_at, "updated_at")

    @classmethod
    def from_row(cls, row: Row) -> User:
        return cls(
            id=_read(row, "id"),
            display_name=_read(row, "display_name"),
            experience_level=_read(row, "experience_level"),
            activity_interests=_read(row, "activity_interests"),
            weekly_activity_target=_read(row, "weekly_activity_target"),
            created_at=_read(row, "created_at"),
            updated_at=_read(row, "updated_at"),
        )


@dataclass(frozen=True, slots=True)
class Activity:
    id: str
    name: str
    description: str
    category: str
    duration_minutes: int
    difficulty: ActivityDifficulty
    base_points: int
    is_active: bool
    created_at: str

    def __post_init__(self) -> None:
        _text(self.id, "id")
        _text(self.name, "name")
        _text(self.description, "description", allow_empty=True)
        _text(self.category, "category")
        _integer(self.duration_minutes, "duration_minutes", minimum=1)
        _choice(
            self.difficulty,
            "difficulty",
            ("beginner", "intermediate", "advanced"),
        )
        _integer(self.base_points, "base_points")
        _boolean(self.is_active, "is_active")
        _timestamp(self.created_at, "created_at")

    @classmethod
    def from_row(cls, row: Row) -> Activity:
        return cls(
            id=_read(row, "id"),
            name=_read(row, "name"),
            description=_read(row, "description"),
            category=_read(row, "category"),
            duration_minutes=_read(row, "duration_minutes"),
            difficulty=_read(row, "difficulty"),
            base_points=_read(row, "base_points"),
            is_active=_boolean(_read(row, "is_active"), "is_active"),
            created_at=_read(row, "created_at"),
        )


@dataclass(frozen=True, slots=True)
class ActivityLog:
    id: str
    user_id: str
    activity_id: str | None
    activity_name_snapshot: str
    duration_minutes: int
    points_earned: int
    notes: str
    completed_at: str

    def __post_init__(self) -> None:
        _text(self.id, "id")
        _text(self.user_id, "user_id")
        _optional_text(self.activity_id, "activity_id")
        _text(self.activity_name_snapshot, "activity_name_snapshot")
        _integer(self.duration_minutes, "duration_minutes", minimum=1)
        _integer(self.points_earned, "points_earned")
        _text(self.notes, "notes", allow_empty=True)
        _timestamp(self.completed_at, "completed_at")

    @classmethod
    def from_row(cls, row: Row) -> ActivityLog:
        return cls(
            id=_read(row, "id"),
            user_id=_read(row, "user_id"),
            activity_id=_read(row, "activity_id"),
            activity_name_snapshot=_read(row, "activity_name_snapshot"),
            duration_minutes=_read(row, "duration_minutes"),
            points_earned=_read(row, "points_earned"),
            notes=_read(row, "notes"),
            completed_at=_read(row, "completed_at"),
        )


@dataclass(frozen=True, slots=True)
class Goal:
    id: str
    user_id: str
    week_start: str
    target_activities: int
    target_minutes: int
    created_at: str
    updated_at: str

    def __post_init__(self) -> None:
        _text(self.id, "id")
        _text(self.user_id, "user_id")
        _text(self.week_start, "week_start")
        if len(self.week_start) != 10:
            raise ValueError("week_start must use YYYY-MM-DD format")

        _integer(
            self.target_activities,
            "target_activities",
            minimum=1,
        )
        if self.target_activities > 14:
            raise ValueError("target_activities cannot exceed 14")

        _integer(self.target_minutes, "target_minutes")
        _timestamp(self.created_at, "created_at")
        _timestamp(self.updated_at, "updated_at")

    @classmethod
    def from_row(cls, row: Row) -> Goal:
        return cls(
            id=_read(row, "id"),
            user_id=_read(row, "user_id"),
            week_start=_read(row, "week_start"),
            target_activities=_read(row, "target_activities"),
            target_minutes=_read(row, "target_minutes"),
            created_at=_read(row, "created_at"),
            updated_at=_read(row, "updated_at"),
        )


@dataclass(frozen=True, slots=True)
class Circle:
    id: str
    name: str
    description: str
    invite_code: str
    weekly_points_target: int
    created_by_user_id: str | None
    is_active: bool
    created_at: str

    def __post_init__(self) -> None:
        _text(self.id, "id")
        _text(self.name, "name")
        _text(self.description, "description", allow_empty=True)
        _text(self.invite_code, "invite_code")
        _integer(
            self.weekly_points_target,
            "weekly_points_target",
            minimum=1,
        )
        _optional_text(self.created_by_user_id, "created_by_user_id")
        _boolean(self.is_active, "is_active")
        _timestamp(self.created_at, "created_at")

    @classmethod
    def from_row(cls, row: Row) -> Circle:
        return cls(
            id=_read(row, "id"),
            name=_read(row, "name"),
            description=_read(row, "description"),
            invite_code=_read(row, "invite_code"),
            weekly_points_target=_read(row, "weekly_points_target"),
            created_by_user_id=_read(row, "created_by_user_id"),
            is_active=_boolean(_read(row, "is_active"), "is_active"),
            created_at=_read(row, "created_at"),
        )


@dataclass(frozen=True, slots=True)
class CircleMember:
    circle_id: str
    user_id: str
    role: CircleRole
    is_active: bool
    joined_at: str
    left_at: str | None

    def __post_init__(self) -> None:
        _text(self.circle_id, "circle_id")
        _text(self.user_id, "user_id")
        _choice(self.role, "role", ("owner", "member"))
        _boolean(self.is_active, "is_active")
        _timestamp(self.joined_at, "joined_at")
        _optional_text(self.left_at, "left_at")

    @classmethod
    def from_row(cls, row: Row) -> CircleMember:
        return cls(
            circle_id=_read(row, "circle_id"),
            user_id=_read(row, "user_id"),
            role=_read(row, "role"),
            is_active=_boolean(_read(row, "is_active"), "is_active"),
            joined_at=_read(row, "joined_at"),
            left_at=_read(row, "left_at"),
        )


@dataclass(frozen=True, slots=True)
class CircleLog:
    id: str
    circle_id: str
    user_id: str
    activity_log_id: str | None
    points_contributed: int
    contributed_at: str

    def __post_init__(self) -> None:
        _text(self.id, "id")
        _text(self.circle_id, "circle_id")
        _text(self.user_id, "user_id")
        _optional_text(self.activity_log_id, "activity_log_id")
        _integer(self.points_contributed, "points_contributed", minimum=1)
        _timestamp(self.contributed_at, "contributed_at")

    @classmethod
    def from_row(cls, row: Row) -> CircleLog:
        return cls(
            id=_read(row, "id"),
            circle_id=_read(row, "circle_id"),
            user_id=_read(row, "user_id"),
            activity_log_id=_read(row, "activity_log_id"),
            points_contributed=_read(row, "points_contributed"),
            contributed_at=_read(row, "contributed_at"),
        )


@dataclass(frozen=True, slots=True)
class PointsHistory:
    id: str
    user_id: str
    activity_log_id: str | None
    source: PointSource
    points_delta: int
    description: str
    created_at: str

    def __post_init__(self) -> None:
        _text(self.id, "id")
        _text(self.user_id, "user_id")
        _optional_text(self.activity_log_id, "activity_log_id")
        _choice(
            self.source,
            "source",
            ("activity", "milestone", "adjustment", "bonus"),
        )

        if isinstance(self.points_delta, bool) or not isinstance(
            self.points_delta, int
        ):
            raise TypeError("points_delta must be an integer")
        if self.points_delta == 0:
            raise ValueError("points_delta cannot be zero")

        _text(self.description, "description", allow_empty=True)
        _timestamp(self.created_at, "created_at")

    @classmethod
    def from_row(cls, row: Row) -> PointsHistory:
        return cls(
            id=_read(row, "id"),
            user_id=_read(row, "user_id"),
            activity_log_id=_read(row, "activity_log_id"),
            source=_read(row, "source"),
            points_delta=_read(row, "points_delta"),
            description=_read(row, "description"),
            created_at=_read(row, "created_at"),
        )


@dataclass(frozen=True, slots=True)
class Milestone:
    id: str
    user_id: str
    milestone_key: str
    title: str
    description: str
    earned_at: str

    def __post_init__(self) -> None:
        _text(self.id, "id")
        _text(self.user_id, "user_id")
        _text(self.milestone_key, "milestone_key")
        _text(self.title, "title")
        _text(self.description, "description", allow_empty=True)
        _timestamp(self.earned_at, "earned_at")

    @classmethod
    def from_row(cls, row: Row) -> Milestone:
        return cls(
            id=_read(row, "id"),
            user_id=_read(row, "user_id"),
            milestone_key=_read(row, "milestone_key"),
            title=_read(row, "title"),
            description=_read(row, "description"),
            earned_at=_read(row, "earned_at"),
        )


@dataclass(frozen=True, slots=True)
class AIConversation:
    id: str
    user_id: str
    role: ConversationRole
    content: str
    created_at: str

    def __post_init__(self) -> None:
        _text(self.id, "id")
        _text(self.user_id, "user_id")
        _choice(self.role, "role", ("user", "assistant"))
        _text(self.content, "content")
        _timestamp(self.created_at, "created_at")

    @classmethod
    def from_row(cls, row: Row) -> AIConversation:
        return cls(
            id=_read(row, "id"),
            user_id=_read(row, "user_id"),
            role=_read(row, "role"),
            content=_read(row, "content"),
            created_at=_read(row, "created_at"),
        )


@dataclass(frozen=True, slots=True)
class UserSettings:
    user_id: str
    notifications_enabled: bool
    ai_history_enabled: bool
    preferred_activity_duration: int
    updated_at: str

    def __post_init__(self) -> None:
        _text(self.user_id, "user_id")
        _boolean(self.notifications_enabled, "notifications_enabled")
        _boolean(self.ai_history_enabled, "ai_history_enabled")
        _integer(
            self.preferred_activity_duration,
            "preferred_activity_duration",
            minimum=1,
        )
        if self.preferred_activity_duration > 180:
            raise ValueError(
                "preferred_activity_duration cannot exceed 180"
            )
        _timestamp(self.updated_at, "updated_at")

    @classmethod
    def from_row(cls, row: Row) -> UserSettings:
        return cls(
            user_id=_read(row, "user_id"),
            notifications_enabled=_boolean(
                _read(row, "notifications_enabled"),
                "notifications_enabled",
            ),
            ai_history_enabled=_boolean(
                _read(row, "ai_history_enabled"),
                "ai_history_enabled",
            ),
            preferred_activity_duration=_read(
                row,
                "preferred_activity_duration",
            ),
            updated_at=_read(row, "updated_at"),
        )


def model_to_dict(model: Any) -> dict[str, Any]:
    """Convert one supported dataclass model to a plain dictionary."""
    if not is_dataclass(model) or isinstance(model, type):
        raise TypeError("model must be a Milestone dataclass instance")
    return asdict(model)


__all__ = [
    "Row",
    "ExperienceLevel",
    "ActivityDifficulty",
    "CircleRole",
    "PointSource",
    "ConversationRole",
    "User",
    "Activity",
    "ActivityLog",
    "Goal",
    "Circle",
    "CircleMember",
    "CircleLog",
    "PointsHistory",
    "Milestone",
    "AIConversation",
    "UserSettings",
    "model_to_dict",
]
