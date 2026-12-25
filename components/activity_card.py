
"""Reusable activity card component for the Milestone Streamlit app."""

from __future__ import annotations

from html import escape
from typing import Literal


ButtonType = Literal["primary", "secondary"]


def _validate_text(
    value: str,
    field_name: str,
    *,
    allow_empty: bool = False,
) -> None:
    """Validate a text argument without modifying its contents."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")

    if not allow_empty and not value.strip():
        raise ValueError(f"{field_name} cannot be empty")


def build_activity_card_html(
    *,
    name: str,
    description: str,
    duration_minutes: int,
    difficulty: str,
    points: int,
    icon: str = "🌱",
) -> str:
    """Build safely escaped HTML for an activity card.

    This helper can be tested without importing Streamlit.
    """
    _validate_text(name, "name")
    _validate_text(
        description,
        "description",
        allow_empty=True,
    )
    _validate_text(difficulty, "difficulty")
    _validate_text(icon, "icon")

    if isinstance(duration_minutes, bool) or not isinstance(
        duration_minutes, int
    ):
        raise TypeError("duration_minutes must be an integer")

    if duration_minutes <= 0:
        raise ValueError(
            "duration_minutes must be greater than zero"
        )

    if isinstance(points, bool) or not isinstance(points, int):
        raise TypeError("points must be an integer")

    if points < 0:
        raise ValueError("points cannot be negative")

    safe_name = escape(name)
    safe_description = escape(description)
    safe_difficulty = escape(difficulty)
    safe_icon = escape(icon)

    description_html = (
        f'<p class="ms-component-caption">'
        f'{safe_description}</p>'
        if description.strip()
        else ""
    )

    return (
        '<article class="ms-activity-card">'
        f'<div class="ms-activity-card__icon" '
        f'aria-hidden="true">{safe_icon}</div>'
        f'<h3 class="ms-activity-card__title">'
        f'{safe_name}</h3>'
        f'{description_html}'
        '<div class="ms-activity-card__meta">'
        f'{duration_minutes} min · '
        f'{safe_difficulty} · {points} points'
        '</div>'
        '</article>'
    )


def render_activity_card(
    *,
    activity_id: str,
    name: str,
    description: str,
    duration_minutes: int,
    difficulty: str = "Beginner",
    points: int = 10,
    icon: str = "🌱",
    button_label: str = "Choose activity",
    button_key_prefix: str = "activity",
    button_type: ButtonType = "primary",
    disabled: bool = False,
) -> bool:
    """Render an activity card and return True when its button is clicked.

    The caller is responsible for performing the activity-start or
    logging action after this function returns True.

    This component does not modify the database.
    """
    _validate_text(activity_id, "activity_id")
    _validate_text(button_label, "button_label")
    _validate_text(button_key_prefix, "button_key_prefix")

    if button_type not in ("primary", "secondary"):
        raise ValueError(
            "button_type must be 'primary' or 'secondary'"
        )

    if not isinstance(disabled, bool):
        raise TypeError("disabled must be a boolean")

    card_html = build_activity_card_html(
        name=name,
        description=description,
        duration_minutes=duration_minutes,
        difficulty=difficulty,
        points=points,
        icon=icon,
    )

    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to render an activity card. "
            "Install project dependencies with: "
            "pip install -r requirements.txt"
        ) from exc

    st.markdown(
        card_html,
        unsafe_allow_html=True,
    )

    return bool(
        st.button(
            button_label,
            key=f"{button_key_prefix}_{activity_id}",
            type=button_type,
            disabled=disabled,
            use_container_width=True,
        )
    )


__all__ = [
    "build_activity_card_html",
    "render_activity_card",
]
