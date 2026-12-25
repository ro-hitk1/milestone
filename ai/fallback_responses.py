
"""Predefined fallback responses for the Milestone AI fitness coach."""

from typing import Dict


FALLBACK_RESPONSES: Dict[str, str] = {
    "general": (
        "I'm here to help you make progress with your fitness journey. "
        "What would you like help with today?"
    ),

    "exercise": (
        "Let's keep movement simple and manageable. Start at a level "
        "that feels comfortable, and build gradually. What type of "
        "activity do you enjoy?"
    ),

    "nutrition": (
        "Healthy eating doesn't need to be complicated. Aim for balanced "
        "meals with a variety of vegetables, fruits, whole grains, and "
        "suitable protein sources. What would you like to improve?"
    ),

    "weight_management": (
        "Progress is about building sustainable habits, not quick fixes. "
        "Focus on regular movement, balanced meals, and consistency "
        "rather than extreme diets."
    ),

    "recovery": (
        "Recovery is an important part of fitness. Give your body enough "
        "rest, avoid pushing through unusual pain, and return gradually "
        "when you feel ready."
    ),

    "safety": (
        "Your safety comes first. Stop exercising if you experience "
        "unusual symptoms. Seek medical advice for concerning or "
        "persistent symptoms. Severe symptoms such as chest pain, "
        "fainting, or severe breathing difficulty need urgent medical care."
    ),

    "off_topic": (
        "I'm Milestone's AI Fitness Coach Assistant, here to help with "
        "exercise, nutrition, and healthy-living questions. "
        "I can't help with unrelated topics, but I'd be happy to "
        "support your fitness journey!"
    ),

    "technical_error": (
        "I'm having a little trouble responding right now. Please try "
        "again in a moment. Your fitness journey doesn't have to stop "
        "because of a temporary technical issue."
    ),

    "rate_limit": (
        "I'm receiving too many requests right now. Please wait a little "
        "and try again. Thanks for your patience!"
    ),
}


CATEGORY_KEYWORDS: Dict[str, tuple] = {
    "safety": (
        "chest pain",
        "fainting",
        "passed out",
        "severe breathing",
        "can't breathe",
        "cannot breathe",
        "dizziness",
        "dizzy",
        "sharp pain",
    ),

    "weight_management": (
        "lose weight",
        "weight loss",
        "fat loss",
        "belly fat",
        "gain weight",
        "weight gain",
    ),

    "nutrition": (
        "food",
        "diet",
        "meal",
        "protein",
        "nutrition",
        "vegetarian",
        "vegan",
        "calories",
        "eating",
    ),

    "recovery": (
        "recovery",
        "rest day",
        "muscle soreness",
        "sore muscles",
        "tired",
        "fatigue",
    ),

    "exercise": (
        "workout",
        "exercise",
        "walking",
        "running",
        "stamina",
        "strength training",
        "muscle",
        "gym",
        "fitness",
    ),
}


def get_fallback_response(category: str = "general") -> str:
    """Return a predefined response for a category."""

    if not isinstance(category, str):
        raise TypeError("Category must be a string.")

    normalized_category = category.strip().lower()

    return FALLBACK_RESPONSES.get(
        normalized_category,
        FALLBACK_RESPONSES["general"],
    )


def detect_fallback_category(question: str) -> str:
    """Detect a likely fallback category using simple keywords."""

    if not isinstance(question, str):
        raise TypeError("Question must be a string.")

    normalized_question = question.strip().lower()

    if not normalized_question:
        return "general"

    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in normalized_question for keyword in keywords):
            return category

    return "general"


def get_fallback_for_question(question: str) -> str:
    """Return a fallback response based on the user's question."""

    category = detect_fallback_category(question)
    return get_fallback_response(category)


def get_error_response(error_type: str = "technical_error") -> str:
    """Return a suitable response for a known technical error."""

    if not isinstance(error_type, str):
        raise TypeError("Error type must be a string.")

    normalized_error = error_type.strip().lower()

    if normalized_error in ("rate_limit", "429", "too_many_requests"):
        return FALLBACK_RESPONSES["rate_limit"]

    return FALLBACK_RESPONSES["technical_error"]


def get_available_categories() -> list:
    """Return all available fallback categories."""

    return list(FALLBACK_RESPONSES.keys())
