
"""Reusable empty-state component for the Milestone Streamlit app.

Empty states explain what is missing and suggest a useful next step without
blaming the user or implying that an absence of activity is a failure.
"""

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
    """Validate text values used by the empty-state component."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")

    if not allow_empty and not value.strip():
        raise ValueError(f"{field_name} cannot be empty")


def build_empty_state_html(
    *,
    title: str,
    description: str,
    icon: str = "🌱",
    eyebrow: str = "A FRESH START",
) -> str:
    """Build safely escaped HTML for an informative empty state."""
    _validate_text(title, "title")
    _validate_text(description, "description")
    _validate_text(icon, "icon")
    _validate_text(eyebrow, "eyebrow", allow_empty=True)

    eyebrow_html = (
        f'<div class="ms-global-eyebrow">{escape(eyebrow)}</div>'
        if eyebrow.strip()
        else ""
    )

    return (
        '<section class="ms-global-empty-state" role="status" '
        'aria-live="polite">'
        f'<div class="ms-empty-state-icon" aria-hidden="true">'
        f'{escape(icon)}</div>'
        f'{eyebrow_html}'
        f'<h3 class="ms-global-empty-title">{escape(title)}</h3>'
        f'<p class="ms-global-empty-description">'
        f'{escape(description)}</p>'
        '</section>'
    )


def render_empty_state(
    *,
    title: str,
    description: str,
    icon: str = "🌱",
    eyebrow: str = "A FRESH START",
    action_label: str | None = None,
    action_key: str = "empty_state_action",
    button_type: ButtonType = "primary",
    disabled: bool = False,
) -> bool:
    """Render an empty state and optionally return whether its button was clicked.

    The caller is responsible for performing the action after this function
    returns True. The component does not modify application or database state.
    """
    markup = build_empty_state_html(
        title=title,
        description=description,
        icon=icon,
        eyebrow=eyebrow,
    )

    if action_label is not None:
        _validate_text(action_label, "action_label")
        _validate_text(action_key, "action_key")

    if button_type not in ("primary", "secondary"):
        raise ValueError("button_type must be 'primary' or 'secondary'")

    if not isinstance(disabled, bool):
        raise TypeError("disabled must be a boolean")

    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to render an empty state. "
            "Install project dependencies with: pip install -r requirements.txt"
        ) from exc

    st.markdown(markup, unsafe_allow_html=True)

    if action_label is None:
        return False

    return bool(
        st.button(
            action_label,
            key=action_key,
            type=button_type,
            disabled=disabled,
            use_container_width=True,
        )
    )


__all__ = [
    "build_empty_state_html",
    "render_empty_state",
]
