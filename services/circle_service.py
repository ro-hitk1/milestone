
"""Momentum Circle business services for the Milestone application.

This module coordinates Circle creation, joining, membership checks,
activity-based contributions, and weekly shared-goal reporting.

SQL operations are delegated to MilestoneRepository.
"""

from __future__ import annotations

import secrets
import sqlite3
import string
from datetime import date, datetime, timedelta, timezone
from os import PathLike
from uuid import uuid4

from database.models import ActivityLog, Circle, CircleLog, CircleMember
from database.repositories import MilestoneRepository


MAX_CIRCLE_MEMBERS = 10
MAX_CIRCLE_NAME_LENGTH = 60
MAX_CIRCLE_DESCRIPTION_LENGTH = 300
INVITE_CODE_LENGTH = 8
INVITE_CODE_ATTEMPTS = 10

DEFAULT_WEEKLY_POINTS_TARGET = 50

_INVITE_ALPHABET = string.ascii_uppercase + string.digits


def _now_timestamp() -> str:
    """Return a timezone-aware UTC timestamp."""
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat(sep=" ")
    )


def _required_text(value: str, field_name: str) -> str:
    """Validate and normalize a required text value."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")

    normalized = value.strip()

    if not normalized:
        raise ValueError(f"{field_name} cannot be empty")

    return normalized


def _validate_positive_integer(value: int, field_name: str) -> int:
    """Validate a positive integer without accepting booleans."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{field_name} must be an integer")

    if value <= 0:
        raise ValueError(f"{field_name} must be greater than zero")

    return value


def _normalize_week_date(value: date | str | None) -> date:
    """Resolve a reference date or the current UTC date."""
    if value is None:
        return datetime.now(timezone.utc).date()

    if isinstance(value, datetime):
        raise TypeError(
            "reference_date must be a date or ISO date string, not datetime"
        )

    if isinstance(value, date):
        return value

    if not isinstance(value, str):
        raise TypeError(
            "reference_date must be a date, ISO string, or None"
        )

    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise ValueError(
            "reference_date must use YYYY-MM-DD format"
        ) from exc


def _generate_invite_code() -> str:
    """Generate an easy-to-share uppercase alphanumeric invite code."""
    return "".join(
        secrets.choice(_INVITE_ALPHABET)
        for _ in range(INVITE_CODE_LENGTH)
    )


class CircleService:
    """Coordinate Momentum Circle operations."""

    def __init__(
        self,
        repository: MilestoneRepository | None = None,
        *,
        database_path: str | PathLike[str] | None = None,
        max_members_per_circle: int = MAX_CIRCLE_MEMBERS,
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

        self.max_members_per_circle = _validate_positive_integer(
            max_members_per_circle,
            "max_members_per_circle",
        )

        self.repository = (
            repository
            if repository is not None
            else MilestoneRepository(database_path)
        )

    def create_circle(
        self,
        owner_user_id: str,
        name: str,
        *,
        description: str = "",
        weekly_points_target: int = DEFAULT_WEEKLY_POINTS_TARGET,
    ) -> Circle:
        """Create a Circle and add its creator as its owner."""
        owner_id = _required_text(owner_user_id, "owner_user_id")
        circle_name = _required_text(name, "name")

        if len(circle_name) > MAX_CIRCLE_NAME_LENGTH:
            raise ValueError(
                f"name cannot exceed {MAX_CIRCLE_NAME_LENGTH} characters"
            )

        if not isinstance(description, str):
            raise TypeError("description must be a string")

        normalized_description = description.strip()

        if len(normalized_description) > MAX_CIRCLE_DESCRIPTION_LENGTH:
            raise ValueError(
                f"description cannot exceed "
                f"{MAX_CIRCLE_DESCRIPTION_LENGTH} characters"
            )

        target = _validate_positive_integer(
            weekly_points_target,
            "weekly_points_target",
        )

        owner = self.repository.get_user(owner_id)

        if owner is None:
            raise LookupError(
                f"User {owner_id!r} does not exist"
            )

        now = _now_timestamp()
        created_circle: Circle | None = None

        for _ in range(INVITE_CODE_ATTEMPTS):
            invite_code = _generate_invite_code()

            if (
                self.repository.get_circle_by_invite_code(invite_code)
                is not None
            ):
                continue

            candidate = Circle(
                id=str(uuid4()),
                name=circle_name,
                description=normalized_description,
                invite_code=invite_code,
                weekly_points_target=target,
                created_by_user_id=owner_id,
                is_active=True,
                created_at=now,
            )

            try:
                created_circle = self.repository.create_circle(candidate)
                break
            except sqlite3.IntegrityError:
                # Retry if an invite code was claimed concurrently.
                continue

        if created_circle is None:
            raise RuntimeError(
                "Could not generate a unique Circle invite code. "
                "Please retry."
            )

        # The repository currently uses separate transactions for these writes.
        self.repository.add_circle_member(
            CircleMember(
                circle_id=created_circle.id,
                user_id=owner_id,
                role="owner",
                is_active=True,
                joined_at=now,
                left_at=None,
            )
        )

        return created_circle

    def join_circle(
        self,
        user_id: str,
        invite_code: str,
    ) -> CircleMember:
        """Join an active Circle using its invitation code.

        Joining an already-active membership is idempotent.
        Previously inactive memberships can be reactivated.
        """
        member_user_id = _required_text(user_id, "user_id")
        code = _required_text(invite_code, "invite_code").upper()

        if self.repository.get_user(member_user_id) is None:
            raise LookupError(
                f"User {member_user_id!r} does not exist"
            )

        circle = self.repository.get_circle_by_invite_code(code)

        if circle is None or not circle.is_active:
            raise LookupError(
                "No active Circle was found for this invite code"
            )

        all_members = self.repository.list_circle_members(
            circle.id,
            active_only=False,
        )

        existing = next(
            (
                member
                for member in all_members
                if member.user_id == member_user_id
            ),
            None,
        )

        if existing is not None and existing.is_active:
            return existing

        active_members = [
            member for member in all_members if member.is_active
        ]

        if len(active_members) >= self.max_members_per_circle:
            raise ValueError(
                f"This Circle has reached its "
                f"{self.max_members_per_circle}-member limit"
            )

        now = _now_timestamp()

        role = existing.role if existing is not None else "member"

        return self.repository.add_circle_member(
            CircleMember(
                circle_id=circle.id,
                user_id=member_user_id,
                role=role,
                is_active=True,
                joined_at=now,
                left_at=None,
            )
        )

    def list_members(
        self,
        circle_id: str,
        *,
        active_only: bool = True,
    ) -> list[CircleMember]:
        """Return the members of an existing Circle."""
        normalized_id = _required_text(circle_id, "circle_id")

        if not isinstance(active_only, bool):
            raise TypeError("active_only must be a boolean")

        if self.repository.get_circle(normalized_id) is None:
            raise LookupError(
                f"Circle {normalized_id!r} does not exist"
            )

        return self.repository.list_circle_members(
            normalized_id,
            active_only=active_only,
        )

    def record_activity_contribution(
        self,
        circle_id: str,
        user_id: str,
        activity_log_id: str,
    ) -> CircleLog:
        """Contribute points from a user's completed activity.

        Points are taken from the persisted activity log, not supplied by
        the caller. An activity log can contribute to a Circle only once.
        """
        normalized_circle_id = _required_text(
            circle_id, "circle_id"
        )
        normalized_user_id = _required_text(
            user_id, "user_id"
        )
        normalized_log_id = _required_text(
            activity_log_id, "activity_log_id"
        )

        circle = self.repository.get_circle(normalized_circle_id)

        if circle is None or not circle.is_active:
            raise LookupError("Circle does not exist or is inactive")

        active_member_ids = {
            member.user_id
            for member in self.repository.list_circle_members(
                normalized_circle_id,
                active_only=True,
            )
        }

        if normalized_user_id not in active_member_ids:
            raise PermissionError(
                "User is not an active member of this Circle"
            )

        activity_log = self.repository.get_activity_log(
            normalized_log_id
        )

        if activity_log is None:
            raise LookupError("Activity log does not exist")

        if activity_log.user_id != normalized_user_id:
            raise PermissionError(
                "Activity log does not belong to the contributing user"
            )

        if activity_log.points_earned <= 0:
            raise ValueError(
                "This activity has no points available to contribute"
            )

        contribution = CircleLog(
            id=str(uuid4()),
            circle_id=normalized_circle_id,
            user_id=normalized_user_id,
            activity_log_id=normalized_log_id,
            points_contributed=activity_log.points_earned,
            contributed_at=_now_timestamp(),
        )

        try:
            return self.repository.record_circle_contribution(
                contribution
            )
        except sqlite3.IntegrityError as exc:
            raise ValueError(
                "This activity has already been contributed to this "
                "Circle, or the contribution conflicts with an existing record."
            ) from exc

    def get_weekly_progress(
        self,
        circle_id: str,
        *,
        reference_date: date | str | None = None,
    ) -> dict[str, int | str] | None:
        """Return shared points for the Monday-to-Monday UTC week."""
        normalized_id = _required_text(circle_id, "circle_id")

        anchor = _normalize_week_date(reference_date)

        week_start = anchor - timedelta(days=anchor.weekday())
        week_end = week_start + timedelta(days=7)

        since = f"{week_start.isoformat()} 00:00:00"

        progress = self.repository.get_circle_progress(
            normalized_id,
            since=since,
        )

        if progress is None:
            return None

        return {
            **progress,
            "week_start": week_start.isoformat(),
            "week_end_exclusive": week_end.isoformat(),
        }

    def get_circle_overview(
        self,
        circle_id: str,
        *,
        reference_date: date | str | None = None,
    ) -> dict[str, object] | None:
        """Return Circle information, active members, and weekly progress."""
        normalized_id = _required_text(circle_id, "circle_id")

        circle = self.repository.get_circle(normalized_id)

        if circle is None:
            return None

        members = self.repository.list_circle_members(
            normalized_id,
            active_only=True,
        )

        progress = self.get_weekly_progress(
            normalized_id,
            reference_date=reference_date,
        )

        return {
            "circle": circle,
            "members": members,
            "progress": progress,
        }


__all__ = [
    "MAX_CIRCLE_MEMBERS",
    "MAX_CIRCLE_NAME_LENGTH",
    "MAX_CIRCLE_DESCRIPTION_LENGTH",
    "INVITE_CODE_LENGTH",
    "DEFAULT_WEEKLY_POINTS_TARGET",
    "CircleService",
]
