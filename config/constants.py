
"""Shared application constants for Milestone.

Keep product identity, design tokens, page labels, and environment-variable
names here so the rest of the application does not duplicate literals.
"""

from types import MappingProxyType
from typing import Final, Mapping


# ---------------------------------------------------------------------------
# Application identity
# ---------------------------------------------------------------------------
APP_NAME: Final[str] = "Milestone"
APP_TAGLINE: Final[str] = "No pressure, just progress."
APP_SLOGAN: Final[str] = "Every rep moves you forward."
APP_VERSION: Final[str] = "0.1.0"
APP_PAGE_TITLE: Final[str] = f"{APP_NAME} | {APP_TAGLINE}"
APP_PAGE_ICON: Final[str] = "🌱"
APP_LAYOUT: Final[str] = "wide"


# ---------------------------------------------------------------------------
# Navigation labels
# These labels correspond to the page files in the pages/ directory.
# ---------------------------------------------------------------------------
PAGE_LABELS: Final[tuple[str, ...]] = (
    "Home",
    "Onboarding",
    "Today's Move",
    "My Circle",
    "Progress",
    "AI Coach",
    "Profile",
)


# ---------------------------------------------------------------------------
# Design tokens
# Values follow the visual specification supplied for Milestone.
# ---------------------------------------------------------------------------
THEME_COLORS: Final[Mapping[str, str]] = MappingProxyType(
    {
        "background": "#050706",
        "top_glow": "#101A10",
        "card": "#0E1410",
        "card_alt": "#151F16",
        "accent": "#B7FF00",
        "text": "#F4F7F2",
        "muted": "#A4AEA5",
        "button_text": "#101800",
        "border": "rgba(255, 255, 255, 0.09)",
        "sidebar_background": "#090E0A",
    }
)

FONT_FAMILY: Final[str] = "Manrope"
CARD_BORDER_RADIUS_PX: Final[int] = 18
CONTENT_MAX_WIDTH_PX: Final[int] = 1180
MOBILE_BREAKPOINT_PX: Final[int] = 640


# ---------------------------------------------------------------------------
# Environment variable names
# Actual secret values must be stored outside source control.
# ---------------------------------------------------------------------------
ENV_GROQ_API_KEY: Final[str] = "GROQ_API_KEY"
ENV_GROQ_MODEL: Final[str] = "GROQ_MODEL"
ENV_DATABASE_PATH: Final[str] = "MILESTONE_DATABASE_PATH"


__all__ = [
    "APP_NAME",
    "APP_TAGLINE",
    "APP_SLOGAN",
    "APP_VERSION",
    "APP_PAGE_TITLE",
    "APP_PAGE_ICON",
    "APP_LAYOUT",
    "PAGE_LABELS",
    "THEME_COLORS",
    "FONT_FAMILY",
    "CARD_BORDER_RADIUS_PX",
    "CONTENT_MAX_WIDTH_PX",
    "MOBILE_BREAKPOINT_PX",
    "ENV_GROQ_API_KEY",
    "ENV_GROQ_MODEL",
    "ENV_DATABASE_PATH",
]
