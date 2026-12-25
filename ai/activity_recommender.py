
"""Activity recommendation engine for the Milestone fitness app."""

from typing import Dict, List, Optional


ACTIVITY_LIBRARY: List[Dict] = [
    {
        "name": "Comfortable Walking",
        "category": "cardio",
        "goals": ["stamina", "general", "weight_management"],
        "levels": ["beginner", "intermediate", "advanced"],
        "duration": 10,
        "equipment": "Comfortable shoes",
        "description": "Walk at a relaxed pace that feels manageable.",
        "intensity": "Low",
        "preferences": ["outdoor", "low_impact", "no_gym"],
    },
    {
        "name": "Marching in Place",
        "category": "cardio",
        "goals": ["stamina", "general"],
        "levels": ["beginner", "intermediate"],
        "duration": 5,
        "equipment": "None",
        "description": "March gently in place, lifting your feet comfortably.",
        "intensity": "Low",
        "preferences": ["indoor", "low_impact", "no_gym"],
    },
    {
        "name": "Gentle Cycling",
        "category": "cardio",
        "goals": ["stamina", "general", "weight_management"],
        "levels": ["beginner", "intermediate", "advanced"],
        "duration": 15,
        "equipment": "Bicycle or stationary cycle",
        "description": "Cycle at a comfortable, steady pace.",
        "intensity": "Low to moderate",
        "preferences": ["outdoor", "indoor", "low_impact"],
    },
    {
        "name": "Chair Squats",
        "category": "strength",
        "goals": ["strength", "general"],
        "levels": ["beginner", "intermediate"],
        "duration": 5,
        "equipment": "Stable chair",
        "description": "Sit down and stand up from a stable chair with control.",
        "intensity": "Low",
        "preferences": ["indoor", "no_gym", "beginner_friendly"],
    },
    {
        "name": "Wall Push-ups",
        "category": "strength",
        "goals": ["strength", "general"],
        "levels": ["beginner", "intermediate"],
        "duration": 5,
        "equipment": "Clear wall space",
        "description": "Place your hands against a wall and perform gentle push-ups.",
        "intensity": "Low",
        "preferences": ["indoor", "no_gym", "beginner_friendly"],
    },
    {
        "name": "Glute Bridges",
        "category": "strength",
        "goals": ["strength", "general"],
        "levels": ["beginner", "intermediate"],
        "duration": 5,
        "equipment": "Exercise mat or comfortable floor",
        "description": "Lie on your back, bend your knees, and gently lift your hips.",
        "intensity": "Low",
        "preferences": ["indoor", "no_gym", "beginner_friendly"],
    },
    {
        "name": "Gentle Stretching",
        "category": "flexibility",
        "goals": ["flexibility", "recovery", "general"],
        "levels": ["beginner", "intermediate", "advanced"],
        "duration": 10,
        "equipment": "None",
        "description": "Perform comfortable, controlled stretches without forcing your range of motion.",
        "intensity": "Low",
        "preferences": ["indoor", "outdoor", "no_gym", "beginner_friendly"],
    },
    {
        "name": "Beginner Yoga",
        "category": "flexibility",
        "goals": ["flexibility", "recovery", "general"],
        "levels": ["beginner", "intermediate"],
        "duration": 15,
        "equipment": "Yoga mat (optional)",
        "description": "Try gentle beginner-friendly poses and controlled breathing.",
        "intensity": "Low",
        "preferences": ["indoor", "no_gym", "beginner_friendly"],
    },
]


VALID_GOALS = {
    "stamina",
    "strength",
    "flexibility",
    "recovery",
    "weight_management",
    "general",
}

VALID_LEVELS = {"beginner", "intermediate", "advanced"}


def _normalize(value: str) -> str:
    """Normalize a string for consistent matching."""

    if not isinstance(value, str):
        raise TypeError("Expected a string value.")

    return value.strip().lower().replace(" ", "_").replace("-", "_")


def recommend_activities(
    goal: str = "general",
    fitness_level: str = "beginner",
    available_minutes: int = 20,
    preferences: Optional[List[str]] = None,
    limit: int = 3,
) -> List[Dict]:
    """
    Recommend activities matching the user's goal and preferences.

    Returns a list of activity dictionaries.
    """

    normalized_goal = _normalize(goal)
    normalized_level = _normalize(fitness_level)

    if normalized_goal not in VALID_GOALS:
        raise ValueError(f"Unsupported fitness goal: {goal}")

    if normalized_level not in VALID_LEVELS:
        raise ValueError(f"Unsupported fitness level: {fitness_level}")

    if isinstance(available_minutes, bool) or not isinstance(available_minutes, int):
        raise TypeError("Available minutes must be an integer.")

    if available_minutes <= 0:
        raise ValueError("Available minutes must be greater than zero.")

    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("Limit must be an integer.")

    if limit <= 0:
        raise ValueError("Limit must be greater than zero.")

    if preferences is None:
        normalized_preferences = []
    else:
        if not isinstance(preferences, list):
            raise TypeError("Preferences must be a list of strings.")

        normalized_preferences = [_normalize(item) for item in preferences]

    matches = []

    for activity in ACTIVITY_LIBRARY:
        if normalized_goal not in activity["goals"]:
            continue

        if normalized_level not in activity["levels"]:
            continue

        if activity["duration"] > available_minutes:
            continue

        if normalized_preferences and not any(
            preference in activity["preferences"]
            for preference in normalized_preferences
        ):
            continue

        matches.append(activity.copy())

    return matches[:limit]


def get_activity_details(activity_name: str) -> Optional[Dict]:
    """Find an activity by its name."""

    normalized_name = _normalize(activity_name)

    for activity in ACTIVITY_LIBRARY:
        if _normalize(activity["name"]) == normalized_name:
            return activity.copy()

    return None


def get_daily_activity_recommendation(
    goal: str = "general",
    fitness_level: str = "beginner",
    available_minutes: int = 20,
) -> Dict:
    """Return one recommended activity and a short coaching message."""

    recommendations = recommend_activities(
        goal=goal,
        fitness_level=fitness_level,
        available_minutes=available_minutes,
        limit=1,
    )

    if not recommendations:
        return {
            "activity": None,
            "message": (
                "No matching activity was found for those preferences. "
                "Try allowing a little more time or choosing another goal."
            ),
        }

    activity = recommendations[0]

    return {
        "activity": activity,
        "message": (
            f"Try {activity['name'].lower()} for "
            f"{activity['duration']} minutes. "
            "Keep the pace comfortable and focus on consistency."
        ),
    }
