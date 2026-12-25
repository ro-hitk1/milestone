
"""Deterministic, history-aware activity recommendations for Milestone.

This service ranks active catalog activities using a user's saved interests,
experience level, preferred activity duration, and recent activity history.

It is deliberately rule-based; it does not call an LLM or make health
recommendations.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from os import PathLike
from typing import Sequence

from database.models import Activity
from database.repositories import MilestoneRepository


DEFAULT_RECOMMENDATION_LIMIT = 3
MAX_RECOMMENDATION_LIMIT = 20
DEFAULT_PREFERRED_DURATION_MINUTES = 10
MAX_AVAILABLE_MINUTES = 180

# Only the most recent activity records are considered for personalization.
ACTIVITY_HISTORY_LIMIT = 30
RECENT_REPEAT_PENALTIES = (18, 12, 6)
CATEGORY_HISTORY_BONUS_PER_ACTIVITY = 2
MAX_CATEGORY_HISTORY_BONUS = 6

_ALLOWED_EXPERIENCE_LEVELS = frozenset(
    {"beginner", "intermediate", "advanced"}
)

_DIFFICULTY_SCORES = {
    "beginner": {
        "beginner": 20,
        "intermediate": 5,
        "advanced": -30,
    },
    "intermediate": {
        "beginner": 10,
        "intermediate": 20,
        "advanced": 0,
    },
    "advanced": {
        "beginner": 5,
        "intermediate": 12,
        "advanced": 20,
    },
}


def _required_text(value: str, field_name: str) -> str:
    """Validate and normalize required text."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")

    normalized = value.strip()

    if not normalized:
        raise ValueError(f"{field_name} cannot be empty")

    return normalized


def _normalize_words(value: str) -> set[str]:
    """Normalize text into case-insensitive alphanumeric tokens."""
    return set(re.findall(r"[a-z0-9]+", value.casefold()))


def _load_interests(serialized_interests: str) -> tuple[str, ...]:
    """Decode the JSON interests stored on the user model."""
    try:
        values = json.loads(serialized_interests)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError(
            "User activity interests contain invalid JSON"
        ) from exc

    if not isinstance(values, list) or not all(
        isinstance(item, str) for item in values
    ):
        raise ValueError(
            "User activity interests must be a JSON list of strings"
        )

    return tuple(item.strip() for item in values if item.strip())


def _validate_limit(limit: int) -> int:
    if isinstance(limit, bool) or not isinstance(limit, int):
        raise TypeError("limit must be an integer")

    if not 1 <= limit <= MAX_RECOMMENDATION_LIMIT:
        raise ValueError(
            f"limit must be between 1 and {MAX_RECOMMENDATION_LIMIT}"
        )

    return limit


def _validate_available_minutes(
    value: int | None,
) -> int | None:
    if value is None:
        return None

    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(
            "available_minutes must be an integer or None"
        )

    if not 1 <= value <= MAX_AVAILABLE_MINUTES:
        raise ValueError(
            f"available_minutes must be between 1 and "
            f"{MAX_AVAILABLE_MINUTES}"
        )

    return value


def _validate_excluded_ids(
    values: Sequence[str],
) -> frozenset[str]:
    if isinstance(values, (str, bytes)) or not isinstance(
        values, Sequence
    ):
        raise TypeError(
            "exclude_activity_ids must be a sequence of strings"
        )

    normalized: set[str] = set()

    for value in values:
        normalized.add(
            _required_text(value, "excluded activity ID")
        )

    return frozenset(normalized)


@dataclass(frozen=True, slots=True)
class ActivityRecommendation:
    """One ranked activity and the reason it was recommended.

    preference_match_score is an internal deterministic ranking score,
    not a health, fitness, or probability measurement.
    """

    activity: Activity
    preference_match_score: int
    reason: str


def _matching_interest(
    activity: Activity,
    interests: tuple[str, ...],
) -> str | None:
    """Return the first saved interest matching activity metadata."""
    category_words = _normalize_words(activity.category)
    name_words = _normalize_words(activity.name)
    description_words = _normalize_words(activity.description)

    for interest in interests:
        normalized_interest = interest.casefold().strip()
        interest_words = _normalize_words(normalized_interest)

        if not interest_words:
            continue

        if normalized_interest == activity.category.casefold().strip():
            return interest

        if interest_words.intersection(
            category_words | name_words | description_words
        ):
            return interest

    return None


def _score_activity(
    activity: Activity,
    *,
    interests: tuple[str, ...],
    experience_level: str,
    preferred_minutes: int,
    recent_repeat_penalty: int = 0,
    category_history_count: int = 0,
) -> tuple[int, str | None]:
    """Calculate a stable score using preferences and activity history."""
    score = 40

    matched_interest = _matching_interest(activity, interests)

    if matched_interest is not None:
        score += 30

    score += _DIFFICULTY_SCORES[experience_level][
        activity.difficulty
    ]

    duration_difference = abs(
        activity.duration_minutes - preferred_minutes
    )

    score += max(0, 15 - (2 * duration_difference))

    # A familiar category receives a small bonus, capped to prevent
    # history from overpowering the user's other preferences.
    category_bonus = min(
        category_history_count * CATEGORY_HISTORY_BONUS_PER_ACTIVITY,
        MAX_CATEGORY_HISTORY_BONUS,
    )
    score += category_bonus

    # Recent repeats are ranked lower, but never automatically excluded.
    score -= recent_repeat_penalty

    return min(max(score, 0), 100), matched_interest


def _get_recent_repeat_penalties(
    activity_logs: Sequence[object],
) -> dict[str, int]:
    """Return temporary penalties for the latest three completed activities.

    The repository returns activity logs in newest-first order.
    Repeated activity IDs are assigned their strongest applicable penalty.
    """
    penalties: dict[str, int] = {}

    for index, log in enumerate(activity_logs[:len(RECENT_REPEAT_PENALTIES)]):
        activity_id = getattr(log, "activity_id", None)

        if not isinstance(activity_id, str) or not activity_id.strip():
            continue

        penalty = RECENT_REPEAT_PENALTIES[index]
        penalties[activity_id] = max(
            penalties.get(activity_id, 0),
            penalty,
        )

    return penalties


def _get_category_history_counts(
    activity_logs: Sequence[object],
    activities: Sequence[Activity],
) -> dict[str, int]:
    """Count recent completed activities by their catalog category."""
    activity_categories = {
        activity.id: activity.category.casefold().strip()
        for activity in activities
    }

    category_counts: dict[str, int] = {}

    for log in activity_logs:
        activity_id = getattr(log, "activity_id", None)

        if not isinstance(activity_id, str):
            continue

        category = activity_categories.get(activity_id)

        if category:
            category_counts[category] = (
                category_counts.get(category, 0) + 1
            )

    return category_counts


def _build_reason(
    activity: Activity,
    *,
    matched_interest: str | None,
    available_minutes: int | None,
    experience_level: str,
    recently_completed: bool = False,
    category_history_count: int = 0,
) -> str:
    if recently_completed:
        return (
            "You completed this activity recently. "
            "It's still available whenever you want to repeat it."
        )

    if matched_interest is not None:
        return f"Matches your interest in {matched_interest}."

    if category_history_count >= 2:
        return (
            f"You have been exploring {activity.category}. "
            "Here's another option in that category."
        )

    if available_minutes is not None:
        return (
            f"Fits your available time of "
            f"{available_minutes} minutes."
        )

    if (
        experience_level == "beginner"
        and activity.difficulty == "beginner"
    ):
        return (
            "A beginner-friendly option to get started "
            "at your own pace."
        )

    return (
        "A simple option to add variety "
        "to your activity routine."
    )


class RecommendationService:
    """Rank catalog activities using preferences and recent user history."""

    def __init__(
        self,
        repository: MilestoneRepository | None = None,
        *,
        database_path: str | PathLike[str] | None = None,
    ) -> None:
        if repository is not None and database_path is not None:
            raise ValueError(
                "Pass either repository or database_path, not both"
            )

        if repository is not None and not isinstance(
            repository,
            MilestoneRepository,
        ):
            raise TypeError(
                "repository must be a MilestoneRepository"
            )

        self.repository = (
            repository
            if repository is not None
            else MilestoneRepository(database_path)
        )

    def get_recommendations(
        self,
        user_id: str,
        *,
        limit: int = DEFAULT_RECOMMENDATION_LIMIT,
        available_minutes: int | None = None,
        category: str | None = None,
        exclude_activity_ids: Sequence[str] = (),
    ) -> list[ActivityRecommendation]:
        """Return ranked active activities for an existing user.

        Recommendations consider saved interests, experience, preferred
        duration, and recent completed activity history.

        When available_minutes is supplied, activities longer than that
        duration are excluded. Recent repeats receive a temporary ranking
        penalty but are not excluded unless explicitly requested.

        An empty result means no catalog activity satisfies the filters.
        """
        normalized_user_id = _required_text(user_id, "user_id")
        normalized_limit = _validate_limit(limit)
        time_budget = _validate_available_minutes(available_minutes)
        excluded_ids = _validate_excluded_ids(
            exclude_activity_ids
        )

        if category is not None:
            if not isinstance(category, str):
                raise TypeError(
                    "category must be a string or None"
                )

            category = category.strip() or None

        user = self.repository.get_user(normalized_user_id)

        if user is None:
            raise LookupError(
                f"User {normalized_user_id!r} does not exist"
            )

        experience_level = user.experience_level

        if experience_level not in _ALLOWED_EXPERIENCE_LEVELS:
            raise ValueError(
                "User has an unsupported experience level"
            )

        interests = _load_interests(user.activity_interests)

        settings = self.repository.get_user_settings(
            normalized_user_id
        )

        preferred_minutes = (
            settings.preferred_activity_duration
            if settings is not None
            else DEFAULT_PREFERRED_DURATION_MINUTES
        )

        if time_budget is not None:
            preferred_minutes = min(
                preferred_minutes,
                time_budget,
            )

        activities = self.repository.list_activities(
            active_only=True,
            category=category,
        )

        # Fetch history once per recommendation request. The repository
        # returns the newest activity logs first.
        activity_logs = self.repository.list_activity_logs(
            normalized_user_id,
            limit=ACTIVITY_HISTORY_LIMIT,
        )

        recent_repeat_penalties = _get_recent_repeat_penalties(
            activity_logs
        )

        category_history_counts = _get_category_history_counts(
            activity_logs,
            activities,
        )

        ranked: list[ActivityRecommendation] = []

        for activity in activities:
            if activity.id in excluded_ids:
                continue

            if (
                time_budget is not None
                and activity.duration_minutes > time_budget
            ):
                continue

            normalized_category = activity.category.casefold().strip()

            category_history_count = category_history_counts.get(
                normalized_category,
                0,
            )

            recent_repeat_penalty = recent_repeat_penalties.get(
                activity.id,
                0,
            )

            score, matched_interest = _score_activity(
                activity,
                interests=interests,
                experience_level=experience_level,
                preferred_minutes=preferred_minutes,
                recent_repeat_penalty=recent_repeat_penalty,
                category_history_count=category_history_count,
            )

            reason = _build_reason(
                activity,
                matched_interest=matched_interest,
                available_minutes=time_budget,
                experience_level=experience_level,
                recently_completed=recent_repeat_penalty > 0,
                category_history_count=category_history_count,
            )

            ranked.append(
                ActivityRecommendation(
                    activity=activity,
                    preference_match_score=score,
                    reason=reason,
                )
            )

        ranked.sort(
            key=lambda item: (
                -item.preference_match_score,
                abs(
                    item.activity.duration_minutes
                    - preferred_minutes
                ),
                item.activity.name.casefold(),
                item.activity.id,
            )
        )

        return ranked[:normalized_limit]

    def get_daily_recommendation(
        self,
        user_id: str,
        *,
        available_minutes: int | None = None,
        exclude_activity_ids: Sequence[str] = (),
    ) -> ActivityRecommendation | None:
        """Return the top recommendation, or None if no activity fits."""
        recommendations = self.get_recommendations(
            user_id,
            limit=1,
            available_minutes=available_minutes,
            exclude_activity_ids=exclude_activity_ids,
        )

        return recommendations[0] if recommendations else None

    def list_available_categories(self) -> tuple[str, ...]:
        """Return sorted categories represented by active activities."""
        activities = self.repository.list_activities(
            active_only=True
        )

        return tuple(
            sorted(
                {activity.category for activity in activities},
                key=str.casefold,
            )
        )


__all__ = [
    "DEFAULT_RECOMMENDATION_LIMIT",
    "MAX_RECOMMENDATION_LIMIT",
    "DEFAULT_PREFERRED_DURATION_MINUTES",
    "MAX_AVAILABLE_MINUTES",
    "ACTIVITY_HISTORY_LIMIT",
    "ActivityRecommendation",
    "RecommendationService",
]
