
"""Shared theme tokens and base CSS for the Milestone Streamlit app."""

from __future__ import annotations

from config.constants import (
    CARD_BORDER_RADIUS_PX,
    CONTENT_MAX_WIDTH_PX,
    FONT_FAMILY,
    MOBILE_BREAKPOINT_PX,
    THEME_COLORS,
)


def get_theme_css() -> str:
    """Return the global CSS theme using the project's design constants."""
    colors = THEME_COLORS

    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

:root {{
    --ms-background: {colors['background']};
    --ms-top-glow: {colors['top_glow']};
    --ms-card: {colors['card']};
    --ms-card-alt: {colors['card_alt']};
    --ms-accent: {colors['accent']};
    --ms-text: {colors['text']};
    --ms-muted: {colors['muted']};
    --ms-button-text: {colors['button_text']};
    --ms-border: {colors['border']};
    --ms-sidebar: {colors['sidebar_background']};
    --ms-radius: {CARD_BORDER_RADIUS_PX}px;
    --ms-content-width: {CONTENT_MAX_WIDTH_PX}px;
    --ms-font: '{FONT_FAMILY}', sans-serif;
}}

html, body, [class*="css"] {{
    font-family: var(--ms-font);
}}

.stApp {{
    color: var(--ms-text);
    background: radial-gradient(
        ellipse at 50% 0%,
        var(--ms-top-glow) 0%,
        var(--ms-background) 52%
    );
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

[data-testid="stSidebar"] {{
    background: var(--ms-sidebar);
    border-right: 1px solid var(--ms-border);
}}

.block-container {{
    max-width: var(--ms-content-width);
    padding-top: 2rem;
    padding-bottom: 3rem;
}}

h1, h2, h3, h4, h5, h6, p, label {{
    color: var(--ms-text);
}}

[data-testid="stMetric"] {{
    background: linear-gradient(
        145deg,
        var(--ms-card-alt),
        var(--ms-card)
    );
    border: 1px solid var(--ms-border);
    border-radius: var(--ms-radius);
    padding: 1rem;
}}

[data-testid="stMetricLabel"] {{
    color: var(--ms-muted);
}}

[data-testid="stMetricValue"] {{
    color: var(--ms-text);
}}

div.stButton > button[kind="primary"] {{
    background: var(--ms-accent);
    color: var(--ms-button-text);
    border: 1px solid transparent;
    border-radius: 999px;
    font-weight: 800;
    min-height: 2.8rem;
}}

div.stButton > button[kind="primary"]:hover {{
    background: #c8ff39;
    color: var(--ms-button-text);
    border-color: transparent;
}}

div.stButton > button[kind="secondary"] {{
    background: var(--ms-card);
    color: var(--ms-text);
    border: 1px solid var(--ms-border);
    border-radius: 999px;
}}

@media (max-width: {MOBILE_BREAKPOINT_PX}px) {{
    .block-container {{
        padding: 1.25rem 1rem 2rem 1rem;
    }}
}}
</style>
"""


def apply_theme() -> None:
    """Apply the global theme to the current Streamlit page."""
    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to apply the Milestone theme. "
            "Install dependencies with: pip install -r requirements.txt"
        ) from exc

    st.markdown(get_theme_css(), unsafe_allow_html=True)


__all__ = ["get_theme_css", "apply_theme"]
