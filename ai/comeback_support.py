
"""Comeback support system for the Milestone fitness app."""

from typing import Dict


COMEBACK_MESSAGES: Dict[str, str] = {
    "missed_workout": (
        "Missing a workout doesn't erase your progress. "
        "You can simply continue with your next planned activity. "
        "No need to make up for missed sessions."
    ),

    "long_break": (
        "Welcome back! You don't need to pick up exactly where you left off. "
        "Start with a comfortable activity and give yourself time to rebuild "
        "your routine."
    ),

    "low_motivation": (
        "It's okay if motivation feels low today. Try choosing one small "
        "activity that feels manageable. Even a short movement session "
        "can help you maintain the habit."
    ),

    "inconsistent_routine": (
        "Building a routine takes time. Instead of aiming for perfection, "
        "choose a realistic schedule that fits your everyday life. "
        "Consistency grows through small, repeatable actions."
    ),

    "discouraged": (
        "Your progress is not defined by one difficult day. "
        "Focus on what you can do next, not on what you missed. "
        "Every rep moves you forward."
    ),

    "returning_after_illness": (
        "Welcome back. Your body may need extra time after an illness. "
        "Resume activity gradually only when you feel well enough. "
        "Seek medical guidance if you're unsure when or how to restart."
    ),

    "returning_after_injury": (
        "It's good that you're thinking about returning to movement. "
        "Follow your healthcare professional's recovery guidance and "
        "avoid exercises that cause pain or conflict with your restrictions."
    ),

    "general": (
        "Welcome back to Milestone! There is no pressure to be perfect. "
        "Choose one manageable step and build from there."
    ),
}


VALID_SITUATIONS = set(COMEBACK_MESSAGES.keys())


def _normalize(value: str) -> str:
    """Normalize a situation label."""

    if not isinstance(value, str):
        raise TypeError("Situation must be a string.")

    return value.strip().lower().replace(" ", "_").replace("-", "_")


def get_comeback_message(situation: str = "general") -> str:
    """Return an encouraging message for a comeback situation."""

    normalized = _normalize(situation)

    return COMEBACK_MESSAGES.get(
        normalized,
        COMEBACK_MESSAGES["general"],
    )


def detect_comeback_situation(user_message: str) -> str:
    """Detect a likely comeback situation from the user's message."""

    if not isinstance(user_message, str):
        raise TypeError("User message must be a string.")

    message = user_message.strip().lower()

    if not message:
        return "general"

    # Health-related situations take priority over general motivation.
    if any(term in message for term in (
        "injury",
        "injured",
        "sprain",
        "fracture",
        "physiotherapy",
        "physical therapy",
    )):
        return "returning_after_injury"

    if any(term in message for term in (
        "illness",
        "sick",
        "fever",
        "infection",
        "flu",
    )):
        return "returning_after_illness"

    if any(term in message for term in (
        "long break",
        "months off",
        "stopped exercising",
        "stopped working out",
        "haven't exercised",
        "havent exercised",
        "haven't worked out",
        "havent worked out",
    )):
        return "long_break"

    if any(term in message for term in (
        "missed workout",
        "missed my workout",
        "skipped workout",
        "skipped my workout",
    )):
        return "missed_workout"

    if any(term in message for term in (
        "no motivation",
        "low motivation",
        "not motivated",
        "can't stay motivated",
        "cant stay motivated",
    )):
        return "low_motivation"

    if any(term in message for term in (
        "inconsistent",
        "can't stick to",
        "cant stick to",
        "irregular routine",
    )):
        return "inconsistent_routine"

    if any(term in message for term in (
        "discouraged",
        "giving up",
        "feel like quitting",
        "feeling like quitting",
        "not making progress",
    )):
        return "discouraged"

    return "general"


def get_comeback_support(user_message: str) -> Dict[str, str]:
    """Return the detected situation and its supportive response."""

    situation = detect_comeback_situation(user_message)

    return {
        "situation": situation,
        "message": get_comeback_message(situation),
    }


def get_comeback_suggestions(situation: str = "general") -> list:
    """Return practical next steps for a comeback situation."""

    normalized = _normalize(situation)

    suggestions = {
        "missed_workout": [
            "Continue with your next planned session.",
            "Avoid doubling your next workout to compensate.",
            "Keep your usual recovery routine.",
        ],
        "long_break": [
            "Start with a comfortable, familiar activity.",
            "Use shorter sessions initially.",
            "Increase activity gradually when it feels manageable.",
        ],
        "low_motivation": [
            "Choose an activity you enjoy.",
            "Set a small and realistic goal.",
            "Try linking movement to an existing daily habit.",
        ],
        "inconsistent_routine": [
            "Choose fewer, realistic weekly sessions.",
            "Set a convenient time for movement.",
            "Track consistency without expecting perfection.",
        ],
        "discouraged": [
            "Focus on one achievable next step.",
            "Notice improvements beyond the weighing scale.",
            "Give yourself time to build sustainable habits.",
        ],
        "returning_after_illness": [
            "Follow medical advice about returning to activity.",
            "Begin gently when cleared and feeling well enough.",
            "Stop if concerning symptoms return.",
        ],
        "returning_after_injury": [
            "Follow your recovery or rehabilitation guidance.",
            "Respect movement restrictions.",
            "Ask your healthcare professional before progressing.",
        ],
        "general": [
            "Choose one small activity.",
            "Set a realistic goal for today.",
            "Remember that progress does not require perfection.",
        ],
    }

    return suggestions.get(normalized, suggestions["general"]).copy()
