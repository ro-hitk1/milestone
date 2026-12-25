
"""Tests for the Milestone activity recommendation engine."""

import unittest

from ai.activity_recommender import (
    ACTIVITY_LIBRARY,
    VALID_GOALS,
    VALID_LEVELS,
    get_activity_details,
    get_daily_activity_recommendation,
    recommend_activities,
)


class TestRecommendActivities(unittest.TestCase):

    def test_default_recommendations(self):
        results = recommend_activities()

        self.assertEqual(len(results), 3)

        for activity in results:
            self.assertIn("name", activity)
            self.assertIn("duration", activity)
            self.assertIn("beginner", activity["levels"])

    def test_strength_goal(self):
        results = recommend_activities(goal="strength")

        self.assertTrue(results)

        for activity in results:
            self.assertIn("strength", activity["goals"])

    def test_stamina_goal(self):
        results = recommend_activities(goal="stamina")

        self.assertTrue(results)

        for activity in results:
            self.assertIn("stamina", activity["goals"])

    def test_fitness_level_filtering(self):
        results = recommend_activities(
            fitness_level="advanced",
            limit=10,
        )

        for activity in results:
            self.assertIn("advanced", activity["levels"])

    def test_available_time_filtering(self):
        results = recommend_activities(
            available_minutes=5,
            limit=10,
        )

        for activity in results:
            self.assertLessEqual(activity["duration"], 5)

    def test_preference_filtering(self):
        results = recommend_activities(
            preferences=["indoor"],
            limit=10,
        )

        self.assertTrue(results)

        for activity in results:
            self.assertIn("indoor", activity["preferences"])

    def test_multiple_preferences_use_any_match(self):
        results = recommend_activities(
            preferences=["outdoor", "beginner_friendly"],
            limit=10,
        )

        for activity in results:
            self.assertTrue(
                any(
                    preference in activity["preferences"]
                    for preference in ["outdoor", "beginner_friendly"]
                )
            )

    def test_result_limit(self):
        results = recommend_activities(limit=2)

        self.assertEqual(len(results), 2)

    def test_limit_larger_than_available_results(self):
        results = recommend_activities(limit=100)

        self.assertLessEqual(len(results), len(ACTIVITY_LIBRARY))

    def test_goal_normalization(self):
        results = recommend_activities(goal="STRENGTH")

        self.assertTrue(results)

    def test_level_normalization(self):
        results = recommend_activities(fitness_level="BEGINNER")

        self.assertTrue(results)

    def test_goal_with_spaces_is_normalized(self):
        results = recommend_activities(goal="weight management")

        self.assertTrue(results)

    def test_no_matching_activities(self):
        results = recommend_activities(
            goal="strength",
            fitness_level="advanced",
            available_minutes=1,
        )

        self.assertEqual(results, [])

    def test_invalid_goal(self):
        with self.assertRaises(ValueError):
            recommend_activities(goal="unsupported")

    def test_invalid_fitness_level(self):
        with self.assertRaises(ValueError):
            recommend_activities(fitness_level="expert")

    def test_invalid_available_minutes_type(self):
        with self.assertRaises(TypeError):
            recommend_activities(available_minutes="20")

    def test_boolean_available_minutes_rejected(self):
        with self.assertRaises(TypeError):
            recommend_activities(available_minutes=True)

    def test_zero_available_minutes_rejected(self):
        with self.assertRaises(ValueError):
            recommend_activities(available_minutes=0)

    def test_negative_available_minutes_rejected(self):
        with self.assertRaises(ValueError):
            recommend_activities(available_minutes=-5)

    def test_invalid_limit_type(self):
        with self.assertRaises(TypeError):
            recommend_activities(limit="3")

    def test_boolean_limit_rejected(self):
        with self.assertRaises(TypeError):
            recommend_activities(limit=True)

    def test_zero_limit_rejected(self):
        with self.assertRaises(ValueError):
            recommend_activities(limit=0)

    def test_negative_limit_rejected(self):
        with self.assertRaises(ValueError):
            recommend_activities(limit=-1)

    def test_preferences_must_be_a_list(self):
        with self.assertRaises(TypeError):
            recommend_activities(preferences="indoor")

    def test_invalid_preference_item_type(self):
        with self.assertRaises(TypeError):
            recommend_activities(preferences=[123])


class TestGetActivityDetails(unittest.TestCase):

    def test_existing_activity_lookup(self):
        activity = get_activity_details("Comfortable Walking")

        self.assertIsNotNone(activity)
        self.assertEqual(activity["name"], "Comfortable Walking")

    def test_activity_lookup_is_case_insensitive(self):
        activity = get_activity_details("comfortable walking")

        self.assertIsNotNone(activity)

    def test_activity_lookup_normalizes_spaces(self):
        activity = get_activity_details("comfortable-walking")

        self.assertIsNotNone(activity)

    def test_unknown_activity_returns_none(self):
        activity = get_activity_details("Unknown Activity")

        self.assertIsNone(activity)

    def test_non_string_activity_name_rejected(self):
        with self.assertRaises(TypeError):
            get_activity_details(123)

    def test_activity_details_returns_copy(self):
        activity = get_activity_details("Comfortable Walking")

        activity["name"] = "Modified Activity"

        original = get_activity_details("Comfortable Walking")

        self.assertEqual(original["name"], "Comfortable Walking")


class TestDailyActivityRecommendation(unittest.TestCase):

    def test_daily_recommendation_structure(self):
        result = get_daily_activity_recommendation()

        self.assertIn("activity", result)
        self.assertIn("message", result)
        self.assertIsInstance(result["message"], str)

    def test_daily_recommendation_returns_activity(self):
        result = get_daily_activity_recommendation(
            goal="strength",
            fitness_level="beginner",
            available_minutes=20,
        )

        self.assertIsNotNone(result["activity"])
        self.assertIn("strength", result["activity"]["goals"])

    def test_daily_recommendation_message_mentions_activity(self):
        result = get_daily_activity_recommendation()

        activity = result["activity"]

        self.assertIn(
            activity["name"].lower(),
            result["message"],
        )

    def test_daily_recommendation_handles_no_match(self):
        result = get_daily_activity_recommendation(
            goal="strength",
            fitness_level="advanced",
            available_minutes=1,
        )

        self.assertIsNone(result["activity"])
        self.assertIn("No matching activity", result["message"])


class TestActivityLibraryIntegrity(unittest.TestCase):

    def test_all_activities_have_required_fields(self):
        required_fields = {
            "name",
            "category",
            "goals",
            "levels",
            "duration",
            "equipment",
            "description",
            "intensity",
            "preferences",
        }

        for activity in ACTIVITY_LIBRARY:
            with self.subTest(activity=activity["name"]):
                self.assertTrue(
                    required_fields.issubset(activity.keys())
                )

    def test_activity_goals_are_supported(self):
        for activity in ACTIVITY_LIBRARY:
            for goal in activity["goals"]:
                self.assertIn(goal, VALID_GOALS)

    def test_activity_levels_are_supported(self):
        for activity in ACTIVITY_LIBRARY:
            for level in activity["levels"]:
                self.assertIn(level, VALID_LEVELS)

    def test_activity_durations_are_positive(self):
        for activity in ACTIVITY_LIBRARY:
            self.assertIsInstance(activity["duration"], int)
            self.assertGreater(activity["duration"], 0)

    def test_recommendations_do_not_modify_library(self):
        original_library = [
            activity.copy() for activity in ACTIVITY_LIBRARY
        ]

        results = recommend_activities()

        if results:
            results[0]["name"] = "Changed Name"

        self.assertEqual(ACTIVITY_LIBRARY, original_library)


if __name__ == "__main__":
    unittest.main()
