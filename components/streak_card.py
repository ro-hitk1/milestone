
"""A gentle consistency card for the Milestone Streamlit app.

The card presents activity consistency without treating missed days as failure.
It can show a current consecutive-active-day count and an optional personal best.
"""

from __future__ import annotations

from html import escape


def _validate_day_count(value: int, field_name: str) -> None:
    """Require a non-negative integer day count (booleans are not accepted)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{field_name} must be an integer")

    if value < 0:
        raise ValueError(f"{field_name} cannot be negative")


def build_streak_card_html(
    *,
    current_streak_days: int,
    best_streak_days: int | None = None,
    message: str | None = None,
) -> str:
    """Build safely escaped HTML for a non-competitive consistency card.

    Args:
        current_streak_days: Consecutive days on which the user logged activity.
        best_streak_days: Optional personal best, never compared with other users.
        message: Optional replacement for the supportive default message.

    Returns:
        HTML markup using the shared Milestone component CSS classes.
    """
    _validate_day_count(current_streak_days, "current_streak_days")

    if best_streak_days is not None:
        _validate_day_count(best_streak_days, "best_streak_days")

        if best_streak_days < current_streak_days:
            raise ValueError(
                "best_streak_days cannot be less than current_streak_days"
            )

    if message is not None and not isinstance(message, str):
        raise TypeError("message must be a string or None")

    if message is not None:
        display_message = message.strip()
    elif current_streak_days == 0:
        display_message = (
            "No active-day streak right now. Your next activity can start "
            "whenever you are ready."
        )
    else:
        display_message = (
            "You have been active for "
            f"{current_streak_days} consecutive "
            f"{'day' if current_streak_days == 1 else 'days'}. "
            "Keep a pace that feels right for you."
        )

    if best_streak_days is None:
        best_html = ""
    else:
        best_html = (
            '<span class="ms-chip">'
            f"Personal best: {best_streak_days} "
            f"{'day' if best_streak_days == 1 else 'days'}"
            "</span>"
        )

    message_html = (
        f'<p class="ms-component-card__description">'
        f"{escape(display_message)}</p>"
        if display_message
        else ""
    )

    day_label = "day" if current_streak_days == 1 else "days"

    return (
        '<article class="ms-component-card" '
        'role="group" aria-label="Your activity consistency">'
        '<div class="ms-component-card__header">'
        '<h3 class="ms-component-card__title">Your rhythm</h3>'
        '<span class="ms-chip ms-chip--accent">No pressure</span>'
        "</div>"
        '<div class="ms-progress-card__value">'
        f"{current_streak_days} {day_label}</div>"
        '<div class="ms-component-card__description">'
        "Consecutive active days</div>"
        f"{message_html}"
        f"{best_html}"
        "</article>"
    )


def render_streak_card(
    *,
    current_streak_days: int,
    best_streak_days: int | None = None,
    message: str | None = None,
) -> None:
    """Render the consistency card in the current Streamlit page."""
    card_html = build_streak_card_html(
        current_streak_days=current_streak_days,
        best_streak_days=best_streak_days,
        message=message,
    )

    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to render a consistency card. "
            "Install project dependencies with: pip install -r requirements.txt"
        ) from exc

    st.markdown(card_html, unsafe_allow_html=True)


__all__ = ["build_streak_card_html", "render_streak_card"]
