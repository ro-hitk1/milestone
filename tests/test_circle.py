
"""Unit tests for the Milestone Momentum Circle service."""

import sqlite3
import unittest
from datetime import date, datetime
from types import SimpleNamespace

from database.models import Circle, CircleLog, CircleMember
from services.circle_service import (
    DEFAULT_WEEKLY_POINTS_TARGET,
    INVITE_CODE_LENGTH,
    MAX_CIRCLE_DESCRIPTION_LENGTH,
    MAX_CIRCLE_MEMBERS,
    MAX_CIRCLE_NAME_LENGTH,
    CircleService,
)


class FakeRepository:
    """In-memory repository fake for CircleService unit tests."""

    def __init__(self):
        self.users = {"user-1", "user-2", "user-3", "user-4"}
        self.circles = {}
        self.members = {}
        self.activity_logs = {}
        self.contributions = []
        self.progress = {}
        self.last_progress_since = None

    def get_user(self, user_id):
        return object() if user_id in self.users else None

    def get_circle_by_invite_code(self, invite_code):
        return next(
            (
                circle
                for circle in self.circles.values()
                if circle.invite_code == invite_code
            ),
            None,
        )

    def create_circle(self, circle):
        if self.get_circle_by_invite_code(circle.invite_code):
            raise sqlite3.IntegrityError("Duplicate invite code")

        self.circles[circle.id] = circle
        return circle

    def get_circle(self, circle_id):
        return self.circles.get(circle_id)

    def add_circle_member(self, member):
        key = (member.circle_id, member.user_id)
        self.members[key] = member
        return member

    def list_circle_members(self, circle_id, active_only=True):
        members = [
            member
            for (stored_circle_id, _), member in self.members.items()
            if stored_circle_id == circle_id
        ]

        if active_only:
            members = [member for member in members if member.is_active]

        return members

    def get_activity_log(self, activity_log_id):
        return self.activity_logs.get(activity_log_id)

    def record_circle_contribution(self, contribution):
        duplicate = any(
            item.circle_id == contribution.circle_id
            and item.activity_log_id == contribution.activity_log_id
            for item in self.contributions
        )

        if duplicate:
            raise sqlite3.IntegrityError("Duplicate contribution")

        self.contributions.append(contribution)
        return contribution

    def get_circle_progress(self, circle_id, since):
        self.last_progress_since = since
        return self.progress.get(circle_id)


class CircleServiceTests(unittest.TestCase):

    def setUp(self):
        self.repository = FakeRepository()

        # Bypass constructor type checking because this suite tests
        # CircleService business logic using an in-memory repository fake.
        self.service = CircleService.__new__(CircleService)
        self.service.repository = self.repository
        self.service.max_members_per_circle = MAX_CIRCLE_MEMBERS

    def create_test_circle(self, owner_id="user-1"):
        return self.service.create_circle(
            owner_id,
            "Test Circle",
            description="A test fitness circle",
        )

    # ---------------------------------------------------------
    # Circle creation
    # ---------------------------------------------------------

    def test_create_circle_successfully(self):
        circle = self.create_test_circle()

        self.assertIsInstance(circle, Circle)
        self.assertEqual(circle.name, "Test Circle")
        self.assertTrue(circle.is_active)

    def test_create_circle_generates_valid_invite_code(self):
        circle = self.create_test_circle()

        self.assertEqual(len(circle.invite_code), INVITE_CODE_LENGTH)
        self.assertRegex(circle.invite_code, r"^[A-Z0-9]+$")

    def test_create_circle_adds_owner_as_member(self):
        circle = self.create_test_circle()

        members = self.service.list_members(circle.id)

        self.assertEqual(len(members), 1)
        self.assertEqual(members[0].user_id, "user-1")
        self.assertEqual(members[0].role, "owner")
        self.assertTrue(members[0].is_active)

    def test_create_circle_uses_default_weekly_target(self):
        circle = self.create_test_circle()

        self.assertEqual(
            circle.weekly_points_target,
            DEFAULT_WEEKLY_POINTS_TARGET,
        )

    def test_create_circle_accepts_custom_description_and_target(self):
        circle = self.service.create_circle(
            "user-1",
            "Fitness Team",
            description="  Stay consistent  ",
            weekly_points_target=100,
        )

        self.assertEqual(circle.description, "Stay consistent")
        self.assertEqual(circle.weekly_points_target, 100)

    def test_create_circle_trims_name(self):
        circle = self.service.create_circle(
            "user-1",
            "  Morning Movers  ",
        )

        self.assertEqual(circle.name, "Morning Movers")

    def test_create_circle_rejects_missing_owner(self):
        with self.assertRaises(LookupError):
            self.service.create_circle("missing-user", "Test Circle")

    def test_create_circle_rejects_empty_owner_id(self):
        with self.assertRaises(ValueError):
            self.service.create_circle("  ", "Test Circle")

    def test_create_circle_rejects_empty_name(self):
        with self.assertRaises(ValueError):
            self.service.create_circle("user-1", "  ")

    def test_create_circle_rejects_non_string_name(self):
        with self.assertRaises(TypeError):
            self.service.create_circle("user-1", 123)

    def test_create_circle_rejects_name_over_limit(self):
        with self.assertRaises(ValueError):
            self.service.create_circle(
                "user-1",
                "A" * (MAX_CIRCLE_NAME_LENGTH + 1),
            )

    def test_create_circle_rejects_non_string_description(self):
        with self.assertRaises(TypeError):
            self.service.create_circle(
                "user-1",
                "Test Circle",
                description=123,
            )

    def test_create_circle_rejects_description_over_limit(self):
        with self.assertRaises(ValueError):
            self.service.create_circle(
                "user-1",
                "Test Circle",
                description="A" * (MAX_CIRCLE_DESCRIPTION_LENGTH + 1),
            )

    def test_create_circle_rejects_zero_weekly_target(self):
        with self.assertRaises(ValueError):
            self.service.create_circle(
                "user-1",
                "Test Circle",
                weekly_points_target=0,
            )

    def test_create_circle_rejects_boolean_weekly_target(self):
        with self.assertRaises(TypeError):
            self.service.create_circle(
                "user-1",
                "Test Circle",
                weekly_points_target=True,
            )

    # ---------------------------------------------------------
    # Joining and membership
    # ---------------------------------------------------------

    def test_join_circle_successfully(self):
        circle = self.create_test_circle()

        member = self.service.join_circle(
            "user-2",
            circle.invite_code,
        )

        self.assertIsInstance(member, CircleMember)
        self.assertEqual(member.user_id, "user-2")
        self.assertEqual(member.role, "member")
        self.assertTrue(member.is_active)

    def test_join_circle_accepts_lowercase_invite_code(self):
        circle = self.create_test_circle()

        member = self.service.join_circle(
            "user-2",
            circle.invite_code.lower(),
        )

        self.assertEqual(member.user_id, "user-2")

    def test_join_circle_rejects_unknown_user(self):
        circle = self.create_test_circle()

        with self.assertRaises(LookupError):
            self.service.join_circle(
                "missing-user",
                circle.invite_code,
            )

    def test_join_circle_rejects_invalid_invite_code(self):
        with self.assertRaises(LookupError):
            self.service.join_circle("user-2", "INVALID1")

    def test_join_circle_rejects_inactive_circle(self):
        circle = self.create_test_circle()

        inactive_circle = Circle(
            id=circle.id,
            name=circle.name,
            description=circle.description,
            invite_code=circle.invite_code,
            weekly_points_target=circle.weekly_points_target,
            created_by_user_id=circle.created_by_user_id,
            is_active=False,
            created_at=circle.created_at,
        )
        self.repository.circles[circle.id] = inactive_circle

        with self.assertRaises(LookupError):
            self.service.join_circle(
                "user-2",
                circle.invite_code,
            )

    def test_join_circle_is_idempotent_for_existing_member(self):
        circle = self.create_test_circle()

        first = self.service.join_circle(
            "user-2",
            circle.invite_code,
        )

        second = self.service.join_circle(
            "user-2",
            circle.invite_code,
        )

        self.assertEqual(first, second)
        self.assertEqual(len(self.service.list_members(circle.id)), 2)

    def test_join_circle_reactivates_inactive_membership(self):
        circle = self.create_test_circle()

        inactive_member = CircleMember(
            circle_id=circle.id,
            user_id="user-2",
            role="member",
            is_active=False,
            joined_at="2026-01-01 10:00:00",
            left_at="2026-01-02 10:00:00",
        )

        self.repository.add_circle_member(inactive_member)

        reactivated = self.service.join_circle(
            "user-2",
            circle.invite_code,
        )

        self.assertTrue(reactivated.is_active)
        self.assertIsNone(reactivated.left_at)

    def test_join_circle_respects_member_limit(self):
        circle = self.create_test_circle()

        self.service.max_members_per_circle = 2

        self.service.join_circle("user-2", circle.invite_code)

        with self.assertRaises(ValueError):
            self.service.join_circle("user-3", circle.invite_code)

    def test_list_members_returns_active_members_by_default(self):
        circle = self.create_test_circle()

        inactive_member = CircleMember(
            circle_id=circle.id,
            user_id="user-2",
            role="member",
            is_active=False,
            joined_at="2026-01-01 10:00:00",
            left_at="2026-01-02 10:00:00",
        )

        self.repository.add_circle_member(inactive_member)

        members = self.service.list_members(circle.id)

        self.assertEqual(len(members), 1)
        self.assertTrue(all(member.is_active for member in members))

    def test_list_members_can_include_inactive_members(self):
        circle = self.create_test_circle()

        inactive_member = CircleMember(
            circle_id=circle.id,
            user_id="user-2",
            role="member",
            is_active=False,
            joined_at="2026-01-01 10:00:00",
            left_at="2026-01-02 10:00:00",
        )

        self.repository.add_circle_member(inactive_member)

        members = self.service.list_members(
            circle.id,
            active_only=False,
        )

        self.assertEqual(len(members), 2)

    def test_list_members_rejects_non_boolean_active_only(self):
        circle = self.create_test_circle()

        with self.assertRaises(TypeError):
            self.service.list_members(circle.id, active_only="yes")

    def test_list_members_rejects_unknown_circle(self):
        with self.assertRaises(LookupError):
            self.service.list_members("missing-circle")

    # ---------------------------------------------------------
    # Activity contributions
    # ---------------------------------------------------------

    def prepare_activity(self, user_id="user-1", points=25):
        self.repository.activity_logs["activity-1"] = SimpleNamespace(
            id="activity-1",
            user_id=user_id,
            points_earned=points,
        )

    def test_record_activity_contribution_successfully(self):
        circle = self.create_test_circle()
        self.prepare_activity()

        contribution = self.service.record_activity_contribution(
            circle.id,
            "user-1",
            "activity-1",
        )

        self.assertIsInstance(contribution, CircleLog)
        self.assertEqual(contribution.points_contributed, 25)
        self.assertEqual(contribution.user_id, "user-1")

    def test_contribution_uses_persisted_activity_points(self):
        circle = self.create_test_circle()
        self.prepare_activity(points=42)

        contribution = self.service.record_activity_contribution(
            circle.id,
            "user-1",
            "activity-1",
        )

        self.assertEqual(contribution.points_contributed, 42)

    def test_contribution_rejects_inactive_circle(self):
        circle = self.create_test_circle()

        inactive_circle = Circle(
            id=circle.id,
            name=circle.name,
            description=circle.description,
            invite_code=circle.invite_code,
            weekly_points_target=circle.weekly_points_target,
            created_by_user_id=circle.created_by_user_id,
            is_active=False,
            created_at=circle.created_at,
        )
        self.repository.circles[circle.id] = inactive_circle

        self.prepare_activity()

        with self.assertRaises(LookupError):
            self.service.record_activity_contribution(
                circle.id,
                "user-1",
                "activity-1",
            )

    def test_contribution_rejects_non_member(self):
        circle = self.create_test_circle()
        self.prepare_activity(user_id="user-2")

        with self.assertRaises(PermissionError):
            self.service.record_activity_contribution(
                circle.id,
                "user-2",
                "activity-1",
            )

    def test_contribution_rejects_missing_activity(self):
        circle = self.create_test_circle()

        with self.assertRaises(LookupError):
            self.service.record_activity_contribution(
                circle.id,
                "user-1",
                "missing-activity",
            )

    def test_contribution_rejects_activity_owned_by_another_user(self):
        circle = self.create_test_circle()
        self.prepare_activity(user_id="user-2")

        with self.assertRaises(PermissionError):
            self.service.record_activity_contribution(
                circle.id,
                "user-1",
                "activity-1",
            )

    def test_contribution_rejects_zero_points(self):
        circle = self.create_test_circle()
        self.prepare_activity(points=0)

        with self.assertRaises(ValueError):
            self.service.record_activity_contribution(
                circle.id,
                "user-1",
                "activity-1",
            )

    def test_contribution_rejects_negative_points(self):
        circle = self.create_test_circle()
        self.prepare_activity(points=-5)

        with self.assertRaises(ValueError):
            self.service.record_activity_contribution(
                circle.id,
                "user-1",
                "activity-1",
            )

    def test_duplicate_contribution_is_rejected(self):
        circle = self.create_test_circle()
        self.prepare_activity()

        self.service.record_activity_contribution(
            circle.id,
            "user-1",
            "activity-1",
        )

        with self.assertRaises(ValueError):
            self.service.record_activity_contribution(
                circle.id,
                "user-1",
                "activity-1",
            )

    # ---------------------------------------------------------
    # Weekly progress
    # ---------------------------------------------------------

    def test_weekly_progress_calculates_monday_start(self):
        circle = self.create_test_circle()
        self.repository.progress[circle.id] = {"total_points": 75}

        result = self.service.get_weekly_progress(
            circle.id,
            reference_date=date(2026, 12, 23),
        )

        self.assertEqual(result["week_start"], "2026-12-21")
        self.assertEqual(
            result["week_end_exclusive"],
            "2026-12-28",
        )

    def test_weekly_progress_accepts_iso_date_string(self):
        circle = self.create_test_circle()
        self.repository.progress[circle.id] = {"total_points": 20}

        result = self.service.get_weekly_progress(
            circle.id,
            reference_date="2026-12-23",
        )

        self.assertEqual(result["week_start"], "2026-12-21")

    def test_weekly_progress_passes_monday_start_to_repository(self):
        circle = self.create_test_circle()
        self.repository.progress[circle.id] = {"total_points": 20}

        self.service.get_weekly_progress(
            circle.id,
            reference_date="2026-12-23",
        )

        self.assertEqual(
            self.repository.last_progress_since,
            "2026-12-21 00:00:00",
        )

    def test_weekly_progress_rejects_invalid_date(self):
        circle = self.create_test_circle()

        with self.assertRaises(ValueError):
            self.service.get_weekly_progress(
                circle.id,
                reference_date="not-a-date",
            )

    def test_weekly_progress_rejects_datetime(self):
        circle = self.create_test_circle()

        with self.assertRaises(TypeError):
            self.service.get_weekly_progress(
                circle.id,
                reference_date=datetime(2026, 12, 23, 10, 0),
            )

    def test_weekly_progress_returns_none_when_unavailable(self):
        circle = self.create_test_circle()

        result = self.service.get_weekly_progress(
            circle.id,
            reference_date="2026-12-23",
        )

        self.assertIsNone(result)

    # ---------------------------------------------------------
    # Circle overview
    # ---------------------------------------------------------

    def test_circle_overview_returns_circle_and_members(self):
        circle = self.create_test_circle()
        self.repository.progress[circle.id] = {"total_points": 50}

        overview = self.service.get_circle_overview(
            circle.id,
            reference_date="2026-12-23",
        )

        self.assertEqual(overview["circle"].id, circle.id)
        self.assertEqual(len(overview["members"]), 1)
        self.assertEqual(overview["progress"]["total_points"], 50)

    def test_circle_overview_returns_none_for_missing_circle(self):
        result = self.service.get_circle_overview("missing-circle")

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
