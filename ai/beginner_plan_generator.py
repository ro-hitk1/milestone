
"""Beginner-friendly fitness plan generator for Milestone."""

from typing import Dict, List


VALID_GOALS = {
    "stamina",
    "strength",
    "flexibility",
    "general",
    "weight_management",
}

VALID_DAYS = {2, 3, 4, 5}

MAX_SESSION_MINUTES = 60
MIN_SESSION_MINUTES = 5


PLAN_TEMPLATES: Dict[str, List[Dict]] = {
    "stamina": [
        {
            "activity": "Comfortable walking",
            "duration": 5,
            "description": "Walk at a pace that allows comfortable conversation.",
        },
        {
            "activity": "Gentle marching in place",
            "duration": 3,
            "description": "March gently without rushing.",
        },
        {
            "activity": "Comfortable walking",
            "duration": 6,
            "description": "Walk at an easy, sustainable pace.",
        },
        {
            "activity": "Gentle stretching",
            "duration": 5,
            "description": "Stretch comfortably without forcing movement.",
        },
    ],
    "strength": [
        {
            "activity": "Chair-assisted squats",
            "duration": 5,
            "description": "Practise controlled sit-to-stand movements.",
        },
        {
            "activity": "Wall push-ups",
            "duration": 5,
            "description": "Perform gentle push-ups against a stable wall.",
        },
        {
            "activity": "Glute bridges",
            "duration": 5,
            "description": "Lift your hips gently while lying on your back.",
        },
        {
            "activity": "Gentle stretching",
            "duration": 5,
            "description": "Finish with comfortable stretches.",
        },
    ],
    "flexibility": [
        {
            "activity": "Gentle neck and shoulder mobility",
            "duration": 5,
            "description": "Move slowly through a comfortable range.",
        },
        {
            "activity": "Cat-Cow movement",
            "duration": 5,
            "description": "Move gently between comfortable spinal positions.",
        },
        {
            "activity": "Gentle hamstring stretching",
            "duration": 5,
            "description": "Avoid bouncing or forcing the stretch.",
        },
        {
            "activity": "Gentle breathing",
            "duration": 5,
            "description": "Relax and breathe naturally.",
        },
    ],
    "general": [
        {
            "activity": "Comfortable walking",
            "duration": 5,
            "description": "Start with an easy walk.",
        },
        {
            "activity": "Chair-assisted squats",
            "duration": 5,
            "description": "Practise controlled sit-to-stand movements.",
        },
        {
            "activity": "Wall push-ups",
            "duration": 5,
            "description": "Perform gentle wall push-ups.",
        },
        {
            "activity": "Gentle stretching",
            "duration": 5,
            "description": "Finish with comfortable stretches.",
        },
    ],
    "weight_management": [
        {
            "activity": "Comfortable walking",
            "duration": 8,
            "description": "Walk at a manageable pace.",
        },
        {
            "activity": "Gentle marching in place",
            "duration": 5,
            "description": "Keep the movement light and controlled.",
        },
        {
            "activity": "Chair-assisted squats",
            "duration": 5,
            "description": "Practise controlled sit-to-stand movements.",
        },
        {
            "activity": "Gentle stretching",
            "duration": 5,
            "description": "Finish with relaxed stretching.",
        },
    ],
}


def _normalize(value: str) -> str:
    """Normalize user input for consistent matching."""

    if not isinstance(value, str):
        raise TypeError("Expected a string.")

    return value.strip().lower().replace(" ", "_").replace("-", "_")


def generate_beginner_plan(
    goal: str = "general",
    days_per_week: int = 3,
    session_minutes: int = 20,
) -> Dict:
    """
    Generate a simple weekly fitness plan.

    Rest days are included automatically. The plan does not assume
    that users should increase intensity every week.
    """

    normalized_goal = _normalize(goal)

    if normalized_goal not in VALID_GOALS:
        raise ValueError(f"Unsupported fitness goal: {goal}")

    if isinstance(days_per_week, bool) or not isinstance(days_per_week, int):
        raise TypeError("Days per week must be an integer.")

    if days_per_week not in VALID_DAYS:
        raise ValueError("Choose between 2 and 5 active days per week.")

    if isinstance(session_minutes, bool) or not isinstance(session_minutes, int):
        raise TypeError("Session duration must be an integer.")

    if not MIN_SESSION_MINUTES <= session_minutes <= MAX_SESSION_MINUTES:
        raise ValueError(
            f"Session duration must be between "
            f"{MIN_SESSION_MINUTES} and {MAX_SESSION_MINUTES} minutes."
        )

    template = PLAN_TEMPLATES[normalized_goal]

    activities = []
    remaining_minutes = session_minutes

    for item in template:
        if remaining_minutes <= 0:
            break

        duration = min(item["duration"], remaining_minutes)

        activities.append({
            "activity": item["activity"],
            "duration": duration,
            "description": item["description"],
        })

        remaining_minutes -= duration

    if remaining_minutes > 0:
        activities.append({
            "activity": "Comfortable cool-down",
            "duration": remaining_minutes,
            "description": (
                "Finish with gentle, comfortable movement "
                "and relaxed breathing."
            ),
        })

    active_days = []

    for day in range(1, days_per_week + 1):
        active_days.append({
            "day": f"Day {day}",
            "activities": [activity.copy() for activity in activities],
            "total_minutes": sum(
                activity["duration"] for activity in activities
            ),
        })

    return {
        "goal": normalized_goal,
        "days_per_week": days_per_week,
        "session_minutes": session_minutes,
        "active_days": active_days,
        "rest_days": 7 - days_per_week,
        "recovery_note": (
            "Use rest days for recovery or comfortable everyday movement. "
            "Repeat the same level if you need more time to adapt."
        ),
        "progression_note": (
            "Increase duration or difficulty only when the current plan "
            "feels comfortable. You do not need to progress every week."
        ),
        "safety_note": (
            "Stop if you experience unusual symptoms. Seek medical advice "
            "for unexplained or persistent breathlessness, pain, or other "
            "concerning symptoms."
        ),
    }


def get_plan_summary(plan: Dict) -> str:
    """Convert a generated plan into a readable summary."""

    if not isinstance(plan, dict):
        raise TypeError("Plan must be a dictionary.")

    lines = [
        f"Your {plan['goal'].replace('_', ' ')} plan",
        f"Active days: {plan['days_per_week']} per week",
        f"Session duration: {plan['session_minutes']} minutes",
        "",
    ]

    for day in plan["active_days"]:
        lines.append(f"{day['day']} ({day['total_minutes']} minutes)")

        for activity in day["activities"]:
            lines.append(
                f"- {activity['activity']}: "
                f"{activity['duration']} minutes"
            )

        lines.append("")

    lines.extend([
        f"Rest days: {plan['rest_days']}",
        plan["recovery_note"],
        plan["progression_note"],
        plan["safety_note"],
    ])

    return "\n".join(lines)
