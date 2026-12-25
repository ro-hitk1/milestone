
"""Reusable supportive messaging components for the Milestone app.

Encouragement is intentionally non-competitive and avoids guilt-based,
medical, or performance-pressure language.
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
from typing import Final, Literal, Mapping
from types import MappingProxyType


EncouragementKind = Literal["gentle", "celebration", "comeback", "circle"]


@dataclass(frozen=True, slots=True)
class EncouragementContent:
    """A short, reusable encouragement message."""

    title: str
    message: str
    icon: str
    variant: EncouragementKind


_DEFAULT_CONTENT: Final[Mapping[str, EncouragementContent]] = MappingProxyType(
    {
        "gentle": EncouragementContent(
            title="Every bit counts",
            message=(
                "A small step is still a step. Choose what feels manageable today."
            ),
            icon="🌱",
            variant="gentle",
        ),
        "celebration": EncouragementContent(
            title="That deserves a moment",
            message=(
                "You showed up for yourself. Take a moment to appreciate that effort."
            ),
            icon="🎉",
            variant="celebration",
        ),
        "comeback": EncouragementContent(
            title="Welcome back",
            message=(
                "A break does not erase your progress. Start again with one "
                "manageable step, at your own pace."
            ),
            icon="💚",
            variant="comeback",
        ),
        "circle": EncouragementContent(
            title="Progress is better shared",
            message=(
                "Every contribution helps your circle move toward its shared goal."
            ),
            icon="🤝",
            variant="circle",
        ),
    }
)

_ALLOWED_VARIANTS: Final[frozenset[str]] = frozenset(_DEFAULT_CONTENT)


def get_encouragement_content(kind: EncouragementKind) -> EncouragementContent:
    """Return predefined, supportive copy for a known message category."""
    if not isinstance(kind, str):
        raise TypeError("kind must be a string")

    normalized_kind = kind.strip().lower()
    try:
        return _DEFAULT_CONTENT[normalized_kind]
    except KeyError as exc:
        available = ", ".join(sorted(_ALLOWED_VARIANTS))
        raise ValueError(
            f"Unknown encouragement kind {kind!r}. Choose from: {available}"
        ) from exc


def build_encouragement_html(
    *,
    title: str,
    message: str,
    icon: str = "🌱",
    variant: EncouragementKind = "gentle",
) -> str:
    """Build safely escaped HTML for a supportive message card."""
    for value, field_name in (
        (title, "title"),
        (message, "message"),
        (icon, "icon"),
    ):
        if not isinstance(value, str):
            raise TypeError(f"{field_name} must be a string")
        if not value.strip():
            raise ValueError(f"{field_name} cannot be empty")

    if not isinstance(variant, str):
        raise TypeError("variant must be a string")

    normalized_variant = variant.strip().lower()
    if normalized_variant not in _ALLOWED_VARIANTS:
        available = ", ".join(sorted(_ALLOWED_VARIANTS))
        raise ValueError(f"variant must be one of: {available}")

    return (
        '<aside class="ms-encouragement" '
        f'data-variant="{escape(normalized_variant, quote=True)}" '
        'role="status" aria-live="polite">'
        f'<span class="ms-encouragement__icon" aria-hidden="true">'
        f'{escape(icon)}</span>'
        f'<div class="ms-encouragement__content">'
        f'<h3 class="ms-encouragement__title">{escape(title)}</h3>'
        f'<p class="ms-encouragement__message">{escape(message)}</p>'
        '</div>'
        '</aside>'
    )


def render_encouragement(
    kind: EncouragementKind = "gentle",
    *,
    title: str | None = None,
    message: str | None = None,
    icon: str | None = None,
) -> None:
    """Render a preset encouragement message with optional text overrides."""
    content = get_encouragement_content(kind)

    if title is not None and not isinstance(title, str):
        raise TypeError("title must be a string or None")
    if message is not None and not isinstance(message, str):
        raise TypeError("message must be a string or None")
    if icon is not None and not isinstance(icon, str):
        raise TypeError("icon must be a string or None")

    markup = build_encouragement_html(
        title=content.title if title is None else title,
        message=content.message if message is None else message,
        icon=content.icon if icon is None else icon,
        variant=content.variant,
    )

    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to render encouragement. "
            "Install project dependencies with: pip install -r requirements.txt"
        ) from exc

    st.markdown(markup, unsafe_allow_html=True)


__all__ = [
    "EncouragementKind",
    "EncouragementContent",
    "get_encouragement_content",
    "build_encouragement_html",
    "render_encouragement",
]
