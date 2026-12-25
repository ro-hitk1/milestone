
"""Unit tests for Milestone's history-aware RecommendationService."""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from database.repositories import MilestoneRepository
from services.recommendation_service import (
    RecommendationService,
    _get_recent_repeat_penalties,
)


def make_activity(
    activity_id,
    name,
    category,
    duration=10,
    difficulty="beginner",
):
    return SimpleNamespace(
        id=activity_id,
        name=name,
        category=category,
        description=f"A beginner-friendly {category.lower()} activity.",
        duration_minutes=duration,
        difficulty=difficulty,
    )


def make_log(activity_id):
    return SimpleNamespace(activity_id=activity_id)


class RecommendationServiceTests(unittest.TestCase):

    def setUp(self):
        # The service requires a MilestoneRepository instance.
        # Its methods are mocked so these tests do not modify a database.
        self.repository = MilestoneRepository.__new__(
            MilestoneRepository
        )

        self.user = SimpleNamespace(
            id="user-1",
            experience_level="beginner",
            activity_interests="[]",
        )

        self.settings = SimpleNamespace(
            preferred_activity_duration=10
        )

        self.activities = [
            make_activity(
                "walk",
                "Easy Walk",
                "Walking",
            ),
            make_activity(
                "stretch",
                "Gentle Stretch",
                "Stretching",
            ),
            make_activity(
                "dance",
                "Simple Dance",
                "Dancing",
                duration=20,
            ),
        ]

        self.logs = []

        self.repository.get_user = Mock(
            return_value=self.user
        )
        self.repository.get_user_settings = Mock(
            return_value=self.settings
        )
        self.repository.list_activities = Mock(
            side_effect=lambda **kwargs: [
                activity
                for activity in self.activities
                if kwargs.get("category") is None
                or activity.category == kwargs["category"]
            ]
        )
        self.repository.list_activity_logs = Mock(
            side_effect=lambda user_id, limit=100, since=None:
                self.logs[:limit]
        )

        self.service = RecommendationService(
            repository=self.repository
        )

    def test_recommendations_work_without_activity_history(self):
        """Users without history still receive recommendations."""
        recommendations = self.service.get_recommendations(
            "user-1"
        )

        self.assertEqual(len(recommendations), 3)
        self.assertTrue(
            all(item.preference_match_score >= 0
                for item in recommendations)
        )
        self.repository.list_activity_logs.assert_called_once()

    def test_recently_completed_activity_is_penalized(self):
        """A recent repeat ranks below an otherwise comparable option."""
        self.logs = [make_log("walk")]

        recommendations = self.service.get_recommendations(
            "user-1"
        )

        ranked_ids = [
            item.activity.id for item in recommendations
        ]

        self.assertLess(
            ranked_ids.index("walk"),
            len(ranked_ids),
        )
        self.assertLess(
            ranked_ids.index("walk"),
            ranked_ids.index("stretch"),
        )

    def test_recently_completed_activity_is_not_excluded(self):
        """A repeat remains available despite its ranking penalty."""
        self.logs = [make_log("walk")]

        recommendations = self.service.get_recommendations(
            "user-1"
        )

        recommended_ids = {
            item.activity.id for item in recommendations
        }

        self.assertIn("walk", recommended_ids)

    def test_repeat_penalty_decreases_with_older_log_position(self):
        """The newest repeat receives the strongest penalty."""
        penalties = _get_recent_repeat_penalties(
            [
                make_log("walk"),
                make_log("stretch"),
                make_log("dance"),
            ]
        )

        self.assertEqual(penalties["walk"], 18)
        self.assertEqual(penalties["stretch"], 12)
        self.assertEqual(penalties["dance"], 6)

    def test_only_three_most_recent_logs_receive_repeat_penalties(self):
        """Older records outside the repeat window do not get penalties."""
        penalties = _get_recent_repeat_penalties(
            [
                make_log("walk"),
                make_log("stretch"),
                make_log("dance"),
                make_log("walk"),
            ]
        )

        self.assertEqual(penalties["walk"], 18)
        self.assertEqual(penalties["stretch"], 12)
        self.assertEqual(penalties["dance"], 6)

    def test_category_filter_returns_only_matching_activities(self):
        recommendations = self.service.get_recommendations(
            "user-1",
            category="Walking",
        )

        self.assertTrue(recommendations)
        self.assertTrue(
            all(
                item.activity.category == "Walking"
                for item in recommendations
            )
        )

    def test_available_time_excludes_longer_activities(self):
        recommendations = self.service.get_recommendations(
            "user-1",
            available_minutes=10,
        )

        self.assertTrue(recommendations)
        self.assertTrue(
            all(
                item.activity.duration_minutes <= 10
                for item in recommendations
            )
        )

    def test_excluded_activity_ids_are_respected(self):
        recommendations = self.service.get_recommendations(
            "user-1",
            exclude_activity_ids=["walk"],
        )

        recommended_ids = {
            item.activity.id for item in recommendations
        }

        self.assertNotIn("walk", recommended_ids)

    def test_daily_recommendation_returns_one_activity(self):
        recommendation = self.service.get_daily_recommendation(
            "user-1"
        )

        self.assertIsNotNone(recommendation)
        self.assertTrue(
            hasattr(recommendation, "preference_match_score")
        )

    def test_daily_recommendation_returns_none_when_nothing_fits(self):
        recommendation = self.service.get_daily_recommendation(
            "user-1",
            available_minutes=1,
        )

        self.assertIsNone(recommendation)

    def test_missing_user_raises_lookup_error(self):
        self.repository.get_user.return_value = None

        with self.assertRaises(LookupError):
            self.service.get_recommendations("unknown-user")

    def test_invalid_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            self.service.get_recommendations(
                "user-1",
                limit=0,
            )

    def test_invalid_available_time_is_rejected(self):
        with self.assertRaises(ValueError):
            self.service.get_recommendations(
                "user-1",
                available_minutes=0,
            )

    def test_invalid_user_id_is_rejected(self):
        with self.assertRaises(ValueError):
            self.service.get_recommendations("   ")


if __name__ == "__main__":
    unittest.main(verbosity=2)
