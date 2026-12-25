
"""Responsive layout styles and helpers for the Milestone Streamlit app.

This module complements styles.theme and styles.global_styles.
It contains responsive CSS only and does not change navigation behavior.
"""

from __future__ import annotations

import streamlit as st

from config.constants import MOBILE_BREAKPOINT_PX


def get_responsive_css() -> str:
    """Return responsive CSS for desktop, tablet, and mobile layouts."""

    breakpoint = MOBILE_BREAKPOINT_PX

    return f"""
<style>
/* Prevent wide content from forcing horizontal scrolling. */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {{
    min-width: 0;
    max-width: 100%;
}}

[data-testid="stMainBlockContainer"] {{
    width: 100%;
    min-width: 0;
}}

/* Shared responsive utility classes. */
.ms-responsive-grid {{
    display: grid;
    gap: 1rem;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    width: 100%;
}}

.ms-responsive-grid--two {{
    grid-template-columns: repeat(2, minmax(0, 1fr));
}}

.ms-responsive-row {{
    align-items: center;
    display: flex;
    flex-wrap: wrap;
    gap: 0.75rem;
    min-width: 0;
}}

.ms-responsive-card {{
    min-width: 0;
    overflow-wrap: anywhere;
    width: 100%;
}}

.ms-responsive-media {{
    height: auto;
    max-width: 100%;
}}

/* Tablet layout. */
@media (min-width: 641px) and (max-width: 900px) {{
    .block-container,
    [data-testid="stMainBlockContainer"] {{
        padding-left: 1.5rem;
        padding-right: 1.5rem;
    }}

    .ms-responsive-grid {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
}}

/* Mobile layout. */
@media (max-width: {breakpoint}px) {{
    .block-container,
    [data-testid="stMainBlockContainer"] {{
        padding-left: 1rem;
        padding-right: 1rem;
        padding-top: 1.25rem;
    }}

    .ms-responsive-grid,
    .ms-responsive-grid--two {{
        grid-template-columns: minmax(0, 1fr);
    }}

    .ms-responsive-row {{
        align-items: stretch;
        flex-direction: column;
    }}

    .ms-responsive-row > * {{
        width: 100%;
    }}

    [data-testid="stHorizontalBlock"] {{
        flex-wrap: wrap;
        gap: 0.75rem;
    }}

    [data-testid="stMetric"] {{
        min-width: 0;
    }}

    div.stButton > button {{
        min-height: 2.75rem;
        width: 100%;
    }}

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {{
        max-width: 100%;
        overflow-x: auto;
    }}
}}
</style>
"""


def apply_responsive_styles() -> None:
    """Inject responsive CSS into the current Streamlit page."""

    st.markdown(
        get_responsive_css(),
        unsafe_allow_html=True,
    )


__all__ = [
    "get_responsive_css",
    "apply_responsive_styles",
]
