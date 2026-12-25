
"""Fictional, repeatable demo data seeding for Milestone."""

from __future__ import annotations

from datetime import date, datetime, timezone
from os import PathLike

from database.connection import get_connection
from database.models import (
    Activity,
    ActivityLog,
    Circle,
    CircleLog,
    CircleMember,
    Goal,
    User,
    UserSettings,
)
from database.repositories import MilestoneRepository
from database.schema import initialize_database


DEMO_USER_ID = "demo-user"
DEMO_CIRCLE_ID = "demo-circle"
DEMO_INVITE_CODE = "MILESTONE-DEMO"

DEMO_ACTIVITY_IDS = (
    "demo-walk-10",
    "demo-stretch-5",
    "demo-desk-break-7",
)

# All names and records below are fictional sample data.
DEMO_PARTICIPANTS = (
    {
        "user_id": DEMO_USER_ID,
        "display_name": "Alex",
        "interests": '["walking", "stretching"]',
        "role": "owner",
        "activity_id": DEMO_ACTIVITY_IDS[0],
        "activity_name": "Easy Walk",
        "duration": 10,
        "points": 10,
        "log_id": "demo-log-walk-001",
        "points_id": "demo-points-walk-001",
        "circle_log_id": "demo-circle-log-walk-001",
    },
    {
        "user_id": "demo-friend-maya",
        "display_name": "Maya",
        "interests": '["stretching"]',
        "role": "member",
        "activity_id": DEMO_ACTIVITY_IDS[1],
        "activity_name": "Gentle Stretch",
        "duration": 5,
        "points": 5,
        "log_id": "demo-log-stretch-001",
        "points_id": "demo-points-stretch-001",
        "circle_log_id": "demo-circle-log-stretch-001",
    },
    {
        "user_id": "demo-friend-jordan",
        "display_name": "Jordan",
        "interests": '["mobility", "walking"]',
        "role": "member",
        "activity_id": DEMO_ACTIVITY_IDS[2],
        "activity_name": "Desk Break",
        "duration": 7,
        "points": 7,
        "log_id": "demo-log-desk-break-001",
        "points_id": "demo-points-desk-break-001",
        "circle_log_id": "demo-circle-log-desk-break-001",
    },
)


def _current_timestamp() -> str:
    """Return a timezone-aware timestamp for audit fields."""
    return (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat(sep=" ")
    )


def _current_week_start() -> str:
    """Return the current week's Monday as an ISO date string."""
    today = date.today()
    monday = date.fromordinal(
        today.toordinal() - today.weekday()
    )
    return monday.isoformat()


def seed_demo_data(
    database_path: str | PathLike[str] | None = None,
) -> dict[str, int]:
    """Initialize the schema and add fictional demo records.

    The operation is idempotent: running it repeatedly does not duplicate
    demo users, activities, goals, memberships, activity logs, points,
    settings, or Circle contributions.

    Existing demo profiles and preferences are preserved.

    This function must be called explicitly. Importing this module never
    writes to a database.
    """
    initialize_database(database_path)

    repository = MilestoneRepository(database_path)
    now = _current_timestamp()

    created = {
        "users": 0,
        "activities": 0,
        "goals": 0,
        "circles": 0,
        "members": 0,
        "activity_logs": 0,
        "circle_logs": 0,
        "user_settings": 0,
    }

    # ---------------------------------------------------------------
    # 1. Create three fictional demo profiles.
    # ---------------------------------------------------------------
    for participant in DEMO_PARTICIPANTS:
        user_id = participant["user_id"]

        if repository.get_user(user_id) is None:
            repository.create_user(
                User(
                    id=user_id,
                    display_name=participant["display_name"],
                    experience_level="beginner",
                    activity_interests=participant["interests"],
                    weekly_activity_target=3,
                    created_at=now,
                    updated_at=now,
                )
            )
            created["users"] += 1

    # ---------------------------------------------------------------
    # 2. Create the beginner activity catalog.
    # ---------------------------------------------------------------
    activities = (
        Activity(
            id=DEMO_ACTIVITY_IDS[0],
            name="Easy Walk",
            description="A relaxed walk at a comfortable pace.",
            category="walking",
            duration_minutes=10,
            difficulty="beginner",
            base_points=10,
            is_active=True,
            created_at=now,
        ),
        Activity(
            id=DEMO_ACTIVITY_IDS[1],
            name="Gentle Stretch",
            description="A short, gentle movement break.",
            category="stretching",
            duration_minutes=5,
            difficulty="beginner",
            base_points=5,
            is_active=True,
            created_at=now,
        ),
        Activity(
            id=DEMO_ACTIVITY_IDS[2],
            name="Desk Break",
            description="A few minutes away from sitting.",
            category="mobility",
            duration_minutes=7,
            difficulty="beginner",
            base_points=7,
            is_active=True,
            created_at=now,
        ),
    )

    for activity in activities:
        if repository.get_activity(activity.id) is None:
            repository.create_activity(activity)
            created["activities"] += 1

    # ---------------------------------------------------------------
    # 3. Create the main demo user's weekly goal.
    # ---------------------------------------------------------------
    week_start = _current_week_start()

    if repository.get_goal(DEMO_USER_ID, week_start) is None:
        repository.upsert_goal(
            Goal(
                id=f"demo-goal-{week_start}",
                user_id=DEMO_USER_ID,
                week_start=week_start,
                target_activities=3,
                target_minutes=30,
                created_at=now,
                updated_at=now,
            )
        )
        created["goals"] += 1

    # ---------------------------------------------------------------
    # 4. Find or create the shared Momentum Circle.
    # ---------------------------------------------------------------
    circle = repository.get_circle(DEMO_CIRCLE_ID)

    if circle is None:
        circle = repository.get_circle_by_invite_code(
            DEMO_INVITE_CODE
        )

    if circle is None:
        circle = Circle(
            id=DEMO_CIRCLE_ID,
            name="The Little Steps Club",
            description=(
                "A fictional demo circle that celebrates shared effort."
            ),
            invite_code=DEMO_INVITE_CODE,
            weekly_points_target=50,
            created_by_user_id=DEMO_USER_ID,
            is_active=True,
            created_at=now,
        )

        repository.create_circle(circle)
        created["circles"] += 1

    # ---------------------------------------------------------------
    # 5. Add all demo participants to the Circle.
    # ---------------------------------------------------------------
    active_members = repository.list_circle_members(
        circle.id,
        active_only=True,
    )

    active_user_ids = {
        member.user_id for member in active_members
    }

    for participant in DEMO_PARTICIPANTS:
        user_id = participant["user_id"]

        if user_id not in active_user_ids:
            repository.add_circle_member(
                CircleMember(
                    circle_id=circle.id,
                    user_id=user_id,
                    role=participant["role"],
                    is_active=True,
                    joined_at=now,
                    left_at=None,
                )
            )
            created["members"] += 1

    # ---------------------------------------------------------------
    # 6. Create sample activity logs and award points atomically.
    # ---------------------------------------------------------------
    for participant in DEMO_PARTICIPANTS:
        log_id = participant["log_id"]

        if repository.get_activity_log(log_id) is None:
            repository.record_activity_with_points(
                ActivityLog(
                    id=log_id,
                    user_id=participant["user_id"],
                    activity_id=participant["activity_id"],
                    activity_name_snapshot=participant["activity_name"],
                    duration_minutes=participant["duration"],
                    points_earned=participant["points"],
                    notes="Fictional sample activity for the demo.",
                    completed_at=now,
                ),
                points_entry_id=participant["points_id"],
                description=(
                    f"Demo activity: {participant['activity_name']}"
                ),
            )

            created["activity_logs"] += 1

    # ---------------------------------------------------------------
    # 7. Create Circle contributions without duplicates.
    # ---------------------------------------------------------------
    with get_connection(database_path) as connection:
        existing_circle_log_ids = {
            row[0]
            for row in connection.execute(
                "SELECT id FROM circle_logs"
            ).fetchall()
        }

    for participant in DEMO_PARTICIPANTS:
        circle_log_id = participant["circle_log_id"]

        if circle_log_id not in existing_circle_log_ids:
            repository.record_circle_contribution(
                CircleLog(
                    id=circle_log_id,
                    circle_id=circle.id,
                    user_id=participant["user_id"],
                    activity_log_id=participant["log_id"],
                    points_contributed=participant["points"],
                    contributed_at=now,
                )
            )

            created["circle_logs"] += 1

    # ---------------------------------------------------------------
    # 8. Create default settings for the primary demo user.
    # AI history is disabled by default.
    # ---------------------------------------------------------------
    if repository.get_user_settings(DEMO_USER_ID) is None:
        repository.save_user_settings(
            UserSettings(
                user_id=DEMO_USER_ID,
                notifications_enabled=True,
                ai_history_enabled=False,
                preferred_activity_duration=10,
                updated_at=now,
            )
        )

        created["user_settings"] += 1

    return created


__all__ = [
    "DEMO_USER_ID",
    "DEMO_CIRCLE_ID",
    "DEMO_INVITE_CODE",
    "DEMO_ACTIVITY_IDS",
    "seed_demo_data",
]
