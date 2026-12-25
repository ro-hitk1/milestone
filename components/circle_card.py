
"""Reusable Momentum Circle card for the Milestone Streamlit app.

This component displays a circle's shared weekly progress. It does not
create circles, manage memberships, or persist contributions; those actions
belong to the circle service and database layers.
"""

from __future__ import annotations

from html import escape


def _validate_text(
    value: str,
    field_name: str,
    *,
    allow_empty: bool = False,
) -> None:
    """Validate text used in the rendered card."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")

    if not allow_empty and not value.strip():
        raise ValueError(f"{field_name} cannot be empty")


def _validate_non_negative_integer(value: int, field_name: str) -> None:
    """Reject booleans, non-integers, and negative counts."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{field_name} must be an integer")

    if value < 0:
        raise ValueError(f"{field_name} cannot be negative")


def build_circle_card_html(
    *,
    circle_name: str,
    description: str,
    member_count: int,
    completed_points: int,
    weekly_target: int,
    icon: str = "👥",
) -> str:
    """Build safely escaped HTML for a shared Momentum Circle card."""
    _validate_text(circle_name, "circle_name")
    _validate_text(description, "description", allow_empty=True)
    _validate_text(icon, "icon")
    _validate_non_negative_integer(member_count, "member_count")
    _validate_non_negative_integer(completed_points, "completed_points")
    _validate_non_negative_integer(weekly_target, "weekly_target")

    if weekly_target == 0:
        raise ValueError("weekly_target must be greater than zero")

    progress_percent = min(
        (completed_points / weekly_target) * 100.0,
        100.0,
    )
    progress_value = f"{progress_percent:.1f}".rstrip("0").rstrip(".")

    member_label = "member" if member_count == 1 else "members"

    description_html = (
        f'<p class="ms-component-card__description">'
        f"{escape(description)}</p>"
        if description.strip()
        else ""
    )

    if completed_points >= weekly_target:
        encouragement = (
            "Your circle reached its shared weekly goal. Nice work, together."
        )
    else:
        encouragement = (
            "Every contribution counts. Everyone can take part "
            "at their own pace."
        )

    return (
        '<article class="ms-circle-card" '
        'role="group" aria-label="Momentum Circle shared goal">'
        '<div class="ms-component-card__header">'
        '<span class="ms-activity-card__icon" aria-hidden="true">'
        f"{escape(icon)}</span>"
        '<span class="ms-chip ms-chip--accent">Shared progress</span>'
        "</div>"
        f'<h3 class="ms-component-card__title">{escape(circle_name)}</h3>'
        f"{description_html}"
        '<div class="ms-circle-card__members">'
        f"{member_count} {member_label}</div>"
        '<div class="ms-progress-card__value">'
        f"{completed_points} / {weekly_target} points</div>"
        '<div class="ms-goal-track" role="progressbar" '
        'aria-label="Shared weekly goal progress" '
        'aria-valuemin="0" aria-valuemax="100" '
        f'aria-valuenow="{progress_value}">'
        '<div class="ms-goal-track__fill" '
        f'style="width: {progress_value}%"></div>'
        "</div>"
        '<p class="ms-component-card__description">'
        f"{escape(encouragement)}</p>"
        "</article>"
    )


def render_circle_card(
    *,
    circle_name: str,
    description: str,
    member_count: int,
    completed_points: int,
    weekly_target: int,
    icon: str = "👥",
) -> None:
    """Render a Momentum Circle card on the current Streamlit page."""
    card_html = build_circle_card_html(
        circle_name=circle_name,
        description=description,
        member_count=member_count,
        completed_points=completed_points,
        weekly_target=weekly_target,
        icon=icon,
    )

    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to render a Momentum Circle card. "
            "Install project dependencies with: pip install -r requirements.txt"
        ) from exc

    st.markdown(card_html, unsafe_allow_html=True)


__all__ = ["build_circle_card_html", "render_circle_card"]
