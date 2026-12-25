
"""Responsive layout helpers for Milestone's Streamlit interface.

These helpers build Streamlit column rows. The responsive CSS in
styles/responsive.py is responsible for adapting those rows to smaller
screens. Browser rendering should still be checked in the running app.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import Any, TypeVar


T = TypeVar("T")

_ALLOWED_GAPS = frozenset({"small", "medium", "large"})


def _validate_columns(columns: int) -> None:
    """Validate the requested number of columns."""
    if isinstance(columns, bool) or not isinstance(columns, int):
        raise TypeError("columns must be an integer")

    if columns < 1:
        raise ValueError("columns must be at least 1")


def _validate_gap(gap: str) -> None:
    """Validate a Streamlit column gap value."""
    if not isinstance(gap, str):
        raise TypeError("gap must be a string")

    if gap not in _ALLOWED_GAPS:
        allowed = ", ".join(sorted(_ALLOWED_GAPS))
        raise ValueError(f"gap must be one of: {allowed}")


def _get_streamlit() -> Any:
    """Import Streamlit only when a layout is actually rendered."""
    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to render responsive layouts. "
            "Install dependencies with: pip install -r requirements.txt"
        ) from exc

    return st


def create_responsive_columns(
    columns: int = 3,
    *,
    gap: str = "medium",
) -> list[Any]:
    """Create Streamlit columns for a responsive content row.

    Use this when the caller needs direct control over each column.

    Mobile stacking is supplied by styles/responsive.py and must be
    applied by the page or app before relying on its visual behavior.
    """
    _validate_columns(columns)
    _validate_gap(gap)

    st = _get_streamlit()

    return list(st.columns(columns, gap=gap))


def render_responsive_grid(
    items: Iterable[T],
    render_item: Callable[[T], Any],
    *,
    columns: int = 3,
    gap: str = "medium",
) -> int:
    """Render iterable items in rows of Streamlit columns.

    Each item is rendered inside its own column container.

    The final row contains only the columns it needs.

    Returns:
        Number of rendered items. Returns zero for an empty iterable.

    Exceptions raised by render_item are intentionally not suppressed,
    keeping application errors visible during development.
    """
    _validate_columns(columns)
    _validate_gap(gap)

    if isinstance(items, (str, bytes)):
        raise TypeError("items must be an iterable of items, not text")

    if not callable(render_item):
        raise TypeError("render_item must be callable")

    materialized_items = tuple(items)

    if not materialized_items:
        return 0

    st = _get_streamlit()

    for start in range(0, len(materialized_items), columns):
        row_items = materialized_items[start:start + columns]

        row_columns = st.columns(
            len(row_items),
            gap=gap,
        )

        for column, item in zip(row_columns, row_items):
            with column:
                render_item(item)

    return len(materialized_items)


__all__ = [
    "create_responsive_columns",
    "render_responsive_grid",
]
