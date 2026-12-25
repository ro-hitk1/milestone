
"""Reusable CSS for Milestone's individual UI components.

The base palette and application-wide styles live in styles.theme and
styles.global_styles. This module defines presentation classes used by
reusable Streamlit components, keeping component markup separate from styling.
"""

from __future__ import annotations


def get_component_styles_css() -> str:
    """Return CSS rules for Milestone cards, controls, and social UI."""
    return r"""
<style>
/* -------------------------------------------------------------------------
   Reusable card layouts
   ------------------------------------------------------------------------- */
.ms-component-card {
    background: linear-gradient(145deg, var(--ms-card-alt, #151F16), var(--ms-card, #0E1410));
    border: 1px solid var(--ms-border, rgba(255, 255, 255, 0.09));
    border-radius: 18px;
    min-width: 0;
    padding: 1.1rem;
}

.ms-component-card--compact {
    padding: 0.85rem 0.95rem;
}

.ms-component-card--featured {
    background: linear-gradient(145deg, #192719, #0E1410);
    border-color: rgba(183, 255, 0, 0.22);
}

.ms-component-card__header {
    align-items: center;
    display: flex;
    flex-wrap: wrap;
    gap: 0.55rem;
    justify-content: space-between;
}

.ms-component-card__title {
    color: var(--ms-text, #F4F7F2);
    font-size: 1rem;
    font-weight: 800;
    line-height: 1.4;
    margin: 0;
}

.ms-component-card__description {
    color: var(--ms-muted, #A4AEA5);
    font-size: 0.82rem;
    line-height: 1.6;
    margin: 0.45rem 0 0;
}

/* -------------------------------------------------------------------------
   Activity cards
   ------------------------------------------------------------------------- */
.ms-activity-card {
    background: var(--ms-card, #0E1410);
    border: 1px solid var(--ms-border, rgba(255, 255, 255, 0.09));
    border-radius: 16px;
    display: flex;
    flex-direction: column;
    gap: 0.45rem;
    height: 100%;
    min-width: 0;
    padding: 1rem;
}

.ms-activity-card__icon {
    align-items: center;
    background: rgba(183, 255, 0, 0.09);
    border-radius: 12px;
    display: inline-flex;
    font-size: 1.3rem;
    height: 2.65rem;
    justify-content: center;
    width: 2.65rem;
}

.ms-activity-card__title {
    color: var(--ms-text, #F4F7F2);
    font-size: 0.96rem;
    font-weight: 800;
    line-height: 1.35;
    margin: 0;
}

.ms-activity-card__meta {
    color: var(--ms-muted, #A4AEA5);
    font-size: 0.76rem;
    line-height: 1.5;
}

/* -------------------------------------------------------------------------
   Momentum Circle and encouragement components
   ------------------------------------------------------------------------- */
.ms-circle-card {
    background: linear-gradient(145deg, #151F16, #0E1410);
    border: 1px solid rgba(183, 255, 0, 0.18);
    border-radius: 18px;
    padding: 1.15rem;
}

.ms-circle-card__members {
    color: var(--ms-muted, #A4AEA5);
    font-size: 0.78rem;
    margin-top: 0.35rem;
}

.ms-encouragement {
    background: rgba(183, 255, 0, 0.07);
    border: 1px solid rgba(183, 255, 0, 0.18);
    border-radius: 12px;
    color: var(--ms-text, #F4F7F2);
    font-size: 0.82rem;
    line-height: 1.55;
    padding: 0.75rem 0.9rem;
}

/* -------------------------------------------------------------------------
   Progress and goal components
   ------------------------------------------------------------------------- */
.ms-progress-card {
    background: var(--ms-card, #0E1410);
    border: 1px solid var(--ms-border, rgba(255, 255, 255, 0.09));
    border-radius: 16px;
    padding: 1rem;
}

.ms-progress-card__value {
    color: var(--ms-text, #F4F7F2);
    font-size: 1.65rem;
    font-weight: 800;
    letter-spacing: -0.04em;
    line-height: 1.25;
}

.ms-progress-card__label {
    color: var(--ms-muted, #A4AEA5);
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}

.ms-goal-track {
    background: rgba(255, 255, 255, 0.1);
    border-radius: 999px;
    height: 9px;
    overflow: hidden;
    width: 100%;
}

.ms-goal-track__fill {
    background: var(--ms-accent, #B7FF00);
    border-radius: inherit;
    height: 100%;
    transition: width 180ms ease-in-out;
}

/* -------------------------------------------------------------------------
   Tags, labels, and small metadata
   ------------------------------------------------------------------------- */
.ms-chip {
    align-items: center;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid var(--ms-border, rgba(255, 255, 255, 0.09));
    border-radius: 999px;
    color: var(--ms-muted, #A4AEA5);
    display: inline-flex;
    font-size: 0.72rem;
    font-weight: 700;
    gap: 0.35rem;
    line-height: 1.4;
    padding: 0.28rem 0.65rem;
}

.ms-chip--accent {
    background: rgba(183, 255, 0, 0.09);
    border-color: rgba(183, 255, 0, 0.22);
    color: var(--ms-accent, #B7FF00);
}

.ms-component-caption {
    color: var(--ms-muted, #A4AEA5);
    font-size: 0.76rem;
    line-height: 1.55;
}

/* -------------------------------------------------------------------------
   Streamlit button refinements
   ------------------------------------------------------------------------- */
.ms-button-row {
    align-items: center;
    display: flex;
    flex-wrap: wrap;
    gap: 0.55rem;
}

.ms-button-hint {
    color: var(--ms-muted, #A4AEA5);
    font-size: 0.74rem;
    line-height: 1.5;
}

/* -------------------------------------------------------------------------
   Responsive behavior
   ------------------------------------------------------------------------- */
@media (max-width: 640px) {
    .ms-component-card,
    .ms-circle-card,
    .ms-progress-card {
        border-radius: 15px;
        padding: 0.9rem;
    }

    .ms-activity-card {
        padding: 0.9rem;
    }

    .ms-progress-card__value {
        font-size: 1.4rem;
    }
}
</style>
"""


def apply_component_styles() -> None:
    """Inject component CSS into the current Streamlit page."""
    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to apply Milestone component styles. "
            "Install project dependencies before running the app."
        ) from exc

    st.markdown(get_component_styles_css(), unsafe_allow_html=True)


__all__ = ["get_component_styles_css", "apply_component_styles"]
