
"""Reusable page navigation helpers for the Milestone Streamlit app.

The project uses Streamlit's built-in multipage support through the existing
pages/ directory. This module provides reusable links to those pages
without introducing a second navigation state or duplicating page routing.
"""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Final, Iterable, Mapping


@dataclass(frozen=True, slots=True)
class NavigationItem:
    """Metadata required to render a link to one application page."""

    key: str
    label: str
    page_path: str
    icon: str
    help_text: str


NAVIGATION_ITEMS: Final[tuple[NavigationItem, ...]] = (
    NavigationItem(
        key="home",
        label="Home",
        page_path="app.py",
        icon="🏠",
        help_text="Your activity overview and next small win.",
    ),
    NavigationItem(
        key="onboarding",
        label="Getting started",
        page_path="pages/02_Onboarding.py",
        icon="🌱",
        help_text="Set your preferences and choose a comfortable starting point.",
    ),
    NavigationItem(
        key="todays_move",
        label="Today's Move",
        page_path="pages/03_Todays_Move.py",
        icon="🏃",
        help_text="Find and record a beginner-friendly activity.",
    ),
    NavigationItem(
        key="my_circle",
        label="My Circle",
        page_path="pages/04_My_Circle.py",
        icon="👥",
        help_text="Work toward a shared weekly goal with friends.",
    ),
    NavigationItem(
        key="progress",
        label="Progress",
        page_path="pages/05_My_Progress.py",
        icon="📈",
        help_text="Review your own activity and milestones over time.",
    ),
    NavigationItem(
        key="ai_coach",
        label="AI Coach",
        page_path="pages/06_AI_Coach.py",
        icon="✨",
        help_text="Get supportive activity ideas and beginner-friendly guidance.",
    ),
    NavigationItem(
        key="profile",
        label="Profile",
        page_path="pages/07_Profile.py",
        icon="👤",
        help_text="Manage your profile and app preferences.",
    ),
)

_NAVIGATION_BY_KEY: Final[Mapping[str, NavigationItem]] = MappingProxyType(
    {item.key: item for item in NAVIGATION_ITEMS}
)


def get_navigation_item(page_key: str) -> NavigationItem:
    """Return one navigation item by its stable key."""

    if not isinstance(page_key, str):
        raise TypeError("page_key must be a string")

    normalized_key = page_key.strip().lower()

    if not normalized_key:
        raise ValueError("page_key cannot be empty")

    try:
        return _NAVIGATION_BY_KEY[normalized_key]
    except KeyError as exc:
        available = ", ".join(_NAVIGATION_BY_KEY)
        raise KeyError(
            f"Unknown navigation key {page_key!r}. Available keys: {available}"
        ) from exc


def get_navigation_items(
    page_keys: Iterable[str] | None = None,
) -> tuple[NavigationItem, ...]:
    """Return all navigation items or a selected ordered subset.

    Duplicate keys are rejected to prevent rendering duplicate links.
    """

    if page_keys is None:
        return NAVIGATION_ITEMS

    if isinstance(page_keys, (str, bytes)):
        raise TypeError("page_keys must be an iterable of page-key strings")

    selected: list[NavigationItem] = []
    seen: set[str] = set()

    for page_key in page_keys:
        item = get_navigation_item(page_key)

        if item.key in seen:
            raise ValueError(f"Duplicate navigation key: {item.key}")

        selected.append(item)
        seen.add(item.key)

    return tuple(selected)


def render_page_link(
    page_key: str,
    *,
    label: str | None = None,
    icon: str | None = None,
    disabled: bool = False,
    width: str | int = "stretch",
) -> None:
    """Render a native Streamlit link to one Milestone page."""

    if not isinstance(disabled, bool):
        raise TypeError("disabled must be a boolean")

    if isinstance(width, bool) or not (
        (isinstance(width, str) and width in {"content", "stretch"})
        or (isinstance(width, int) and width > 0)
    ):
        raise ValueError(
            "width must be 'content', 'stretch', or a positive integer"
        )

    item = get_navigation_item(page_key)

    if label is not None and not isinstance(label, str):
        raise TypeError("label must be a string or None")

    if icon is not None and not isinstance(icon, str):
        raise TypeError("icon must be a string or None")

    resolved_label = item.label if label is None else label.strip()
    resolved_icon = item.icon if icon is None else icon.strip()

    if not resolved_label:
        raise ValueError("label cannot be empty")

    if not resolved_icon:
        raise ValueError("icon cannot be empty")

    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to render page navigation. "
            "Install dependencies with: pip install -r requirements.txt"
        ) from exc

    st.page_link(
        item.page_path,
        label=resolved_label,
        icon=resolved_icon,
        help=item.help_text,
        disabled=disabled,
        width=width,
    )


def render_navigation_links(
    page_keys: Iterable[str] = ("todays_move", "my_circle", "ai_coach"),
    *,
    columns: int = 3,
    width: str | int = "stretch",
) -> None:
    """Render selected page links in rows of Streamlit columns.

    This is intended for contextual shortcuts inside page content. The
    built-in sidebar navigation remains responsible for global navigation.
    """

    if isinstance(columns, bool) or not isinstance(columns, int) or columns < 1:
        raise ValueError("columns must be a positive integer")

    items = get_navigation_items(page_keys)

    if not items:
        return

    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to render page navigation. "
            "Install dependencies with: pip install -r requirements.txt"
        ) from exc

    for start in range(0, len(items), columns):
        row_items = items[start : start + columns]
        column_containers = st.columns(len(row_items))

        for column_container, item in zip(column_containers, row_items):
            with column_container:
                render_page_link(item.key, width=width)


__all__ = [
    "NavigationItem",
    "NAVIGATION_ITEMS",
    "get_navigation_item",
    "get_navigation_items",
    "render_page_link",
    "render_navigation_links",
]
