
"""Reusable weekly-goal card for the Milestone Streamlit app.

This component displays progress toward a personal weekly target. It does not
calculate activity totals or persist goal data; those responsibilities belong
to the progress service and database layers.
"""

from __future__ import annotations

from html import escape


def _validate_text(
    value: str,
    field_name: str,
    *,
    allow_empty: bool = False,
) -> None:
    """Validate text values used by the rendered component."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")

    if not allow_empty and not value.strip():
        raise ValueError(f"{field_name} cannot be empty")


def _validate_count(value: int, field_name: str, *, allow_zero: bool) -> None:
    """Validate a non-negative integer count without accepting booleans."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{field_name} must be an integer")

    minimum = 0 if allow_zero else 1

    if value < minimum:
        if allow_zero:
            raise ValueError(f"{field_name} cannot be negative")

        raise ValueError(f"{field_name} must be greater than zero")


def build_weekly_goal_html(
    *,
    completed: int,
    target: int,
    unit_label: str = "activities",
    title: str = "Your weekly goal",
    description: str = "",
    period_label: str = "THIS WEEK",
) -> str:
    """Build safely escaped HTML for a personal weekly-goal card.

    Args:
        completed: Number of units completed so far. May exceed the target.
        target: Positive number of units in the weekly goal.
        unit_label: Display label such as activities, minutes, or points.
        title: Card heading.
        description: Optional explanatory text.
        period_label: Short period label displayed above the goal.

    Returns:
        HTML markup using CSS classes from styles/component_styles.py.
    """
    _validate_count(completed, "completed", allow_zero=True)
    _validate_count(target, "target", allow_zero=False)
    _validate_text(unit_label, "unit_label")
    _validate_text(title, "title")
    _validate_text(description, "description", allow_empty=True)
    _validate_text(period_label, "period_label")

    progress_percent = min((completed / target) * 100.0, 100.0)

    progress_value = (
        f"{progress_percent:.1f}".rstrip("0").rstrip(".")
    )

    is_complete = completed >= target
    remaining = max(target - completed, 0)

    if is_complete:
        status_text = (
            "You've reached your weekly goal. "
            "Take a moment to celebrate your effort."
        )
        status_class = "ms-chip ms-chip--accent"
        status_label = "GOAL REACHED"
    else:
        remaining_label = (
            "Just 1 more"
            if remaining == 1
            else f"{remaining} {unit_label}"
        )

        status_text = (
            f"{remaining_label} to go. "
            "Keep moving at a pace that feels right for you."
        )

        status_class = "ms-chip"
        status_label = "IN PROGRESS"

    description_html = (
        f'<p class="ms-component-card__description">'
        f"{escape(description)}</p>"
        if description.strip()
        else ""
    )

    return (
        '<article class="ms-component-card ms-component-card--featured" '
        'role="group" aria-label="Weekly goal progress">'

        '<div class="ms-component-card__header">'
        f'<span class="ms-global-eyebrow">'
        f"{escape(period_label)}</span>"
        f'<span class="{status_class}">{status_label}</span>'
        '</div>'

        f'<h3 class="ms-component-card__title">'
        f"{escape(title)}</h3>"

        f"{description_html}"

        '<div class="ms-progress-card__value">'
        f"{completed} / {target} {escape(unit_label)}</div>"

        '<div class="ms-goal-track" role="progressbar" '
        'aria-label="Weekly goal completion" '
        'aria-valuemin="0" aria-valuemax="100" '
        f'aria-valuenow="{progress_value}">'

        '<div class="ms-goal-track__fill" '
        f'style="width: {progress_value}%"></div>'

        '</div>'

        '<p class="ms-component-card__description">'
        f"{escape(status_text)}</p>"

        '</article>'
    )


def render_weekly_goal(
    *,
    completed: int,
    target: int,
    unit_label: str = "activities",
    title: str = "Your weekly goal",
    description: str = "",
    period_label: str = "THIS WEEK",
) -> None:
    """Render a weekly-goal card on the current Streamlit page."""
    card_html = build_weekly_goal_html(
        completed=completed,
        target=target,
        unit_label=unit_label,
        title=title,
        description=description,
        period_label=period_label,
    )

    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to render a weekly-goal card. "
            "Install project dependencies with: "
            "pip install -r requirements.txt"
        ) from exc

    st.markdown(
        card_html,
        unsafe_allow_html=True,
    )


__all__ = [
    "build_weekly_goal_html",
    "render_weekly_goal",
]
