
"""Reusable progress card component for the Milestone Streamlit app."""

from __future__ import annotations

from html import escape
import math
from numbers import Real


def _validate_text(
    value: str,
    field_name: str,
    *,
    allow_empty: bool = False,
) -> None:
    """Validate a text argument used in the card markup."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")

    if not allow_empty and not value.strip():
        raise ValueError(f"{field_name} cannot be empty")


def _format_value(value: str | int | float) -> str:
    """Validate and format a metric value for display."""
    if isinstance(value, bool) or not isinstance(value, (str, Real)):
        raise TypeError("value must be a string or a real number")

    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("value must be a finite number")

    formatted = str(value)
    if not formatted.strip():
        raise ValueError("value cannot be empty")

    return formatted


def _validate_progress(progress: int | float | None) -> float | None:
    """Validate an optional percentage and return it as a float."""
    if progress is None:
        return None

    if isinstance(progress, bool) or not isinstance(progress, Real):
        raise TypeError("progress must be a number between 0 and 100")

    progress_value = float(progress)

    if not math.isfinite(progress_value) or not 0 <= progress_value <= 100:
        raise ValueError("progress must be between 0 and 100")

    return progress_value


def build_progress_card_html(
    *,
    label: str,
    value: str | int | float,
    caption: str = "",
    progress: int | float | None = None,
    progress_label: str = "",
) -> str:
    """Build safely escaped HTML for a progress or metric card.

    Args:
        label: Short metric label, such as WEEKLY ACTIVITY.
        value: Display value, such as 3 / 4 or 120.
        caption: Optional supporting text.
        progress: Optional completion percentage from 0 to 100.
        progress_label: Optional accessible label for the progress bar.

    Returns:
        HTML markup using the CSS classes from styles/component_styles.py.
    """
    _validate_text(label, "label")
    _validate_text(caption, "caption", allow_empty=True)
    _validate_text(progress_label, "progress_label", allow_empty=True)

    display_value = _format_value(value)
    progress_value = _validate_progress(progress)

    caption_html = (
        f'<p class="ms-component-caption">{escape(caption)}</p>'
        if caption.strip()
        else ""
    )

    progress_html = ""

    if progress_value is not None:
        accessible_label = progress_label.strip() or label.strip()

        progress_html = (
            '<div class="ms-goal-track" '
            'role="progressbar" '
            f'aria-label="{escape(accessible_label, quote=True)}" '
            'aria-valuemin="0" '
            'aria-valuemax="100" '
            f'aria-valuenow="{progress_value:g}">'
            f'<div class="ms-goal-track__fill" '
            f'style="width: {progress_value:g}%"></div>'
            '</div>'
        )

    return (
        '<article class="ms-progress-card">'
        f'<div class="ms-progress-card__label">{escape(label)}</div>'
        f'<div class="ms-progress-card__value">'
        f'{escape(display_value)}</div>'
        f'{caption_html}'
        f'{progress_html}'
        '</article>'
    )


def render_progress_card(
    *,
    label: str,
    value: str | int | float,
    caption: str = "",
    progress: int | float | None = None,
    progress_label: str = "",
) -> None:
    """Render a progress card in the current Streamlit page."""
    card_html = build_progress_card_html(
        label=label,
        value=value,
        caption=caption,
        progress=progress,
        progress_label=progress_label,
    )

    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to render a progress card. "
            "Install project dependencies with: "
            "pip install -r requirements.txt"
        ) from exc

    st.markdown(card_html, unsafe_allow_html=True)


__all__ = [
    "build_progress_card_html",
    "render_progress_card",
]
