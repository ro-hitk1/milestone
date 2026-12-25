
"""Reusable global CSS helpers for Milestone's Streamlit interface.

This module contains shared page, card, status, progress, and form styles.
The base color palette and Streamlit-wide theme are defined in styles.theme.
"""

from __future__ import annotations


def get_global_styles_css() -> str:
    """Return reusable CSS classes for Milestone pages and components."""
    return """
<style>
/* -------------------------------------------------------------------------
   Page typography and section spacing
   ------------------------------------------------------------------------- */
.ms-global-eyebrow {
    color: #B7FF00;
    font-size: 0.72rem;
    font-weight: 800;
    letter-spacing: 0.13em;
    line-height: 1.5;
    text-transform: uppercase;
}

.ms-global-page-title {
    color: #F4F7F2;
    font-size: clamp(1.9rem, 4vw, 2.8rem);
    font-weight: 800;
    letter-spacing: -0.05em;
    line-height: 1.15;
    margin: 0.35rem 0 0.55rem;
}

.ms-global-page-description {
    color: #A4AEA5;
    font-size: 0.94rem;
    line-height: 1.7;
    margin: 0 0 1.35rem;
    max-width: 720px;
}

.ms-global-section-title {
    color: #F4F7F2;
    font-size: 1.12rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 1.4;
    margin: 1.5rem 0 0.8rem;
}

.ms-global-muted {
    color: #A4AEA5;
}

/* -------------------------------------------------------------------------
   Shared surfaces and cards
   ------------------------------------------------------------------------- */
.ms-global-surface {
    background: #0E1410;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 18px;
    padding: 1rem 1.1rem;
}

.ms-global-card {
    background: linear-gradient(145deg, #151F16 0%, #0E1410 100%);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 18px;
    min-width: 0;
    padding: 1.1rem 1.2rem;
}

.ms-global-card-label {
    color: #A4AEA5;
    font-size: 0.73rem;
    font-weight: 700;
    letter-spacing: 0.055em;
    text-transform: uppercase;
}

.ms-global-card-value {
    color: #F4F7F2;
    font-size: clamp(1.45rem, 3vw, 1.9rem);
    font-weight: 800;
    letter-spacing: -0.045em;
    line-height: 1.25;
    margin-top: 0.4rem;
}

.ms-global-card-caption {
    color: #A4AEA5;
    font-size: 0.78rem;
    line-height: 1.55;
    margin-top: 0.35rem;
}

/* -------------------------------------------------------------------------
   Status badges and callouts
   ------------------------------------------------------------------------- */
.ms-global-badge {
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 999px;
    color: #F4F7F2;
    display: inline-block;
    font-size: 0.72rem;
    font-weight: 700;
    line-height: 1.4;
    padding: 0.25rem 0.6rem;
}

.ms-global-badge[data-variant="accent"] {
    background: rgba(183, 255, 0, 0.1);
    border-color: rgba(183, 255, 0, 0.28);
    color: #B7FF00;
}

.ms-global-badge[data-variant="success"] {
    background: rgba(72, 187, 120, 0.1);
    border-color: rgba(72, 187, 120, 0.28);
    color: #9BE6B2;
}

.ms-global-badge[data-variant="warning"] {
    background: rgba(255, 190, 70, 0.1);
    border-color: rgba(255, 190, 70, 0.25);
    color: #FFD18A;
}

.ms-global-callout {
    background: #0E1410;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-left: 3px solid #B7FF00;
    border-radius: 12px;
    color: #A4AEA5;
    font-size: 0.84rem;
    line-height: 1.6;
    padding: 0.8rem 0.95rem;
}

.ms-global-callout[data-variant="warning"] {
    border-left-color: #FFC15E;
}

.ms-global-callout[data-variant="success"] {
    border-left-color: #79D99A;
}

/* -------------------------------------------------------------------------
   Progress indicators
   ------------------------------------------------------------------------- */
.ms-global-progress-track {
    background: rgba(255, 255, 255, 0.09);
    border-radius: 999px;
    height: 9px;
    overflow: hidden;
    width: 100%;
}

.ms-global-progress-fill {
    background: #B7FF00;
    border-radius: inherit;
    height: 100%;
    min-width: 0;
}

.ms-global-divider {
    background: rgba(255, 255, 255, 0.09);
    border: 0;
    height: 1px;
    margin: 1rem 0;
}

/* -------------------------------------------------------------------------
   Empty states and compact metadata
   ------------------------------------------------------------------------- */
.ms-global-empty-state {
    background: #0E1410;
    border: 1px dashed rgba(255, 255, 255, 0.16);
    border-radius: 18px;
    padding: 1.6rem 1.1rem;
    text-align: center;
}

.ms-global-empty-title {
    color: #F4F7F2;
    font-size: 1rem;
    font-weight: 800;
    margin: 0.45rem 0 0.25rem;
}

.ms-global-empty-description {
    color: #A4AEA5;
    font-size: 0.82rem;
    line-height: 1.6;
    margin: 0 auto;
    max-width: 440px;
}

.ms-global-meta {
    align-items: center;
    color: #A4AEA5;
    display: flex;
    flex-wrap: wrap;
    font-size: 0.76rem;
    gap: 0.45rem 0.8rem;
}

/* -------------------------------------------------------------------------
   Streamlit form controls
   ------------------------------------------------------------------------- */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input {
    background: #0E1410;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 12px;
    color: #F4F7F2;
}

[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus,
[data-testid="stNumberInput"] input:focus,
[data-testid="stDateInput"] input:focus {
    border-color: #B7FF00;
    box-shadow: 0 0 0 1px #B7FF00;
}

[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    background: #0E1410;
    border-color: rgba(255, 255, 255, 0.12);
    border-radius: 12px;
    color: #F4F7F2;
}

[data-testid="stExpander"] {
    background: #0E1410;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 14px;
}

[data-testid="stForm"] {
    background: #0E1410;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 16px;
    padding: 1rem;
}

/* -------------------------------------------------------------------------
   Responsive adjustments
   ------------------------------------------------------------------------- */
@media (max-width: 640px) {
    .ms-global-card {
        border-radius: 15px;
        padding: 0.95rem;
    }

    .ms-global-section-title {
        margin-top: 1.2rem;
    }

    .ms-global-empty-state {
        padding: 1.2rem 0.85rem;
    }
}
</style>
"""


def apply_global_styles() -> None:
    """Inject reusable global CSS into the current Streamlit page."""
    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to apply Milestone's global styles. "
            "Install project dependencies before running the app."
        ) from exc

    st.markdown(get_global_styles_css(), unsafe_allow_html=True)


__all__ = ["get_global_styles_css", "apply_global_styles"]
