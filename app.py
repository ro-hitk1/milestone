
"""Milestone: beginner-first social fitness app entry point."""

import streamlit as st

from config.settings import load_settings


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title="Milestone | No pressure, just progress",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

settings = load_settings()

# A user with a profile should see their personalized dashboard,
# never the fictional landing-page statistics.
if st.session_state.get("milestone_user_id"):
    st.switch_page("pages/01_Home.py")


# ---------------------------------------------------------
# CUSTOM THEME
# ---------------------------------------------------------

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --ms-bg: #050706;
    --ms-glow: #101A10;
    --ms-card: #0E1410;
    --ms-card-alt: #151F16;
    --ms-lime: #B7FF00;
    --ms-text: #F4F7F2;
    --ms-muted: #A4AEA5;
    --ms-border: rgba(255, 255, 255, 0.09);
}

html, body, [class*="css"] {
    font-family: 'Manrope', sans-serif;
}

.stApp {
    background: radial-gradient(
        ellipse at 50% 0%,
        var(--ms-glow) 0%,
        var(--ms-bg) 52%
    );
    color: var(--ms-text);
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #090E0A;
    border-right: 1px solid var(--ms-border);
}

.block-container {
    max-width: 1180px;
    padding-top: 2.2rem;
    padding-bottom: 3rem;
}

.ms-eyebrow {
    color: var(--ms-lime);
    font-size: 0.74rem;
    font-weight: 800;
    letter-spacing: 0.14em;
    text-transform: uppercase;
}

.ms-heading {
    color: var(--ms-text);
    font-size: clamp(2.1rem, 4.5vw, 3.25rem);
    font-weight: 800;
    letter-spacing: -0.055em;
    line-height: 1.12;
    margin: 0.45rem 0 0.6rem 0;
}

.ms-subheading {
    color: var(--ms-muted);
    font-size: 0.96rem;
    line-height: 1.7;
    max-width: 680px;
    margin-bottom: 1.5rem;
}

.ms-section-title {
    color: var(--ms-text);
    font-size: 1.15rem;
    font-weight: 800;
    margin: 1.65rem 0 0.85rem 0;
}

.ms-card {
    background: linear-gradient(145deg, var(--ms-card-alt), var(--ms-card));
    border: 1px solid var(--ms-border);
    border-radius: 18px;
    padding: 1.15rem 1.2rem;
    min-height: 132px;
}

.ms-card-label {
    color: var(--ms-muted);
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.045em;
}

.ms-card-value {
    color: var(--ms-text);
    font-size: 1.9rem;
    font-weight: 800;
    letter-spacing: -0.045em;
    line-height: 1.25;
    margin-top: 0.5rem;
}

.ms-card-note {
    color: var(--ms-lime);
    font-size: 0.76rem;
    margin-top: 0.25rem;
}

.ms-feature-card {
    background: linear-gradient(145deg, var(--ms-card-alt), var(--ms-card));
    border: 1px solid var(--ms-border);
    border-radius: 18px;
    padding: 1.25rem;
    min-height: 190px;
}

.ms-feature-title {
    color: var(--ms-text);
    font-size: 1.35rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    margin: 0.45rem 0;
}

.ms-muted {
    color: var(--ms-muted);
    font-size: 0.84rem;
    line-height: 1.65;
}

.ms-activity-card {
    background: var(--ms-card);
    border: 1px solid var(--ms-border);
    border-radius: 16px;
    min-height: 145px;
    padding: 1rem;
}

.ms-activity-icon {
    font-size: 1.55rem;
    margin-bottom: 0.35rem;
}

.ms-activity-name {
    color: var(--ms-text);
    font-size: 0.95rem;
    font-weight: 800;
    margin-bottom: 0.2rem;
}

.ms-demo-note {
    background: rgba(183, 255, 0, 0.07);
    border: 1px solid rgba(183, 255, 0, 0.2);
    border-radius: 12px;
    color: var(--ms-muted);
    font-size: 0.78rem;
    padding: 0.75rem 0.9rem;
}

.ms-nav-card {
    background: linear-gradient(145deg, var(--ms-card-alt), var(--ms-card));
    border: 1px solid var(--ms-border);
    border-radius: 16px;
    padding: 1rem;
    min-height: 115px;
}

.ms-nav-title {
    color: var(--ms-text);
    font-size: 1rem;
    font-weight: 800;
    margin-bottom: 0.35rem;
}

@media (max-width: 640px) {
    .block-container {
        padding: 1.25rem 1rem 2.25rem 1rem;
    }

    .ms-card {
        min-height: 112px;
        padding: 1rem;
    }

    .ms-feature-card {
        min-height: 165px;
    }
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------

with st.sidebar:
    st.markdown("## 🌱 Milestone")
    st.caption("No pressure, just progress.")
    st.divider()

    st.markdown("**YOUR PACE. YOUR PROGRESS.**")
    st.markdown(
        "Small actions count. Build a routine that feels achievable, "
        "and celebrate the effort you put in."
    )

    st.divider()
    st.caption("Every rep moves you forward.")


# ---------------------------------------------------------
# MAIN HEADER
# ---------------------------------------------------------

st.markdown(
    '<div class="ms-eyebrow">YOUR JOURNEY, YOUR PACE</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="ms-heading">Small steps.<br>Real momentum.</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="ms-subheading">'
    'Welcome to Milestone. You do not need to be an expert or do '
    'everything at once. Start with one small action and build from there.'
    '</div>',
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# FIRST-TIME USER EXPERIENCE
# ---------------------------------------------------------

if not settings.demo_mode:
    st.markdown(
        '<div class="ms-section-title">Your journey starts here</div>',
        unsafe_allow_html=True,
    )

    st.write(
        "Create your profile to get activity suggestions, "
        "track your progress, and build a routine at your own pace."
    )

    st.page_link(
        "pages/02_Onboarding.py",
        label="Create your profile",
        icon="🌱",
        width="stretch",
    )

else:
    # Demo preview is shown only before a user creates a profile.
    st.markdown(
        '<div class="ms-demo-note">'
        'DEMO PREVIEW · You are viewing fictional sample data to explore '
        'Milestone. Your personalized dashboard will appear after you '
        'create your profile. Your progress and activity history will '
        'build as you log activities.'
        '</div>',
        unsafe_allow_html=True,
    )

    # -----------------------------------------------------
    # SAMPLE PROGRESS SNAPSHOT
    # -----------------------------------------------------

    st.markdown(
        '<div class="ms-section-title">Your progress snapshot</div>',
        unsafe_allow_html=True,
    )

    statistics = [
        ("MOMENTUM POINTS", "120", "Sample points earned"),
        ("ACTIVE DAYS", "3", "Sample activity days"),
        ("WEEKLY GOAL", "3 / 4", "Sample weekly target"),
    ]

    stat_columns = st.columns(3)

    for column, (label, value, note) in zip(
        stat_columns,
        statistics,
    ):
        with column:
            st.markdown(
                f'<div class="ms-card">'
                f'<div class="ms-card-label">{label}</div>'
                f'<div class="ms-card-value">{value}</div>'
                f'<div class="ms-card-note">{note}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # -----------------------------------------------------
    # SAMPLE NEXT SMALL WIN
    # -----------------------------------------------------

    st.markdown(
        '<div class="ms-section-title">Your next small win</div>',
        unsafe_allow_html=True,
    )

    left_column, right_column = st.columns(
        [1.2, 1],
        gap="large",
    )

    with left_column:
        st.markdown(
            '<div class="ms-feature-card">'
            '<div class="ms-eyebrow">A BEGINNER-FRIENDLY IDEA</div>'
            '<div class="ms-feature-title">Take a 10-minute walk</div>'
            '<p class="ms-muted">A simple, equipment-free way to get moving. '
            'Choose a comfortable pace and stop whenever you need to.</p>'
            '<div class="ms-card-note">10 MINUTES · BEGINNER FRIENDLY</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    with right_column:
        st.markdown(
            '<div class="ms-feature-card">'
            '<div class="ms-eyebrow">MOMENTUM CIRCLE · DEMO</div>'
            '<div class="ms-feature-title">Better together.</div>'
            '<p class="ms-muted">A shared weekly goal lets friends contribute '
            'at their own pace. The group celebrates progress together.</p>'
            '<div class="ms-card-note">'
            'SAMPLE GROUP PROGRESS · 12 / 20 POINTS'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )

    # -----------------------------------------------------
    # SAMPLE ACTIVITIES
    # -----------------------------------------------------

    st.markdown(
        '<div class="ms-section-title">Small ways to get started</div>',
        unsafe_allow_html=True,
    )

    activities = [
        ("🚶", "Easy walk", "10 minutes · Beginner"),
        ("🧘", "Gentle stretch", "5 minutes · Beginner"),
        ("🌿", "Movement break", "7 minutes · Beginner"),
    ]

    activity_columns = st.columns(3)

    for column, (icon, name, detail) in zip(
        activity_columns,
        activities,
    ):
        with column:
            st.markdown(
                f'<div class="ms-activity-card">'
                f'<div class="ms-activity-icon">{icon}</div>'
                f'<div class="ms-activity-name">{name}</div>'
                f'<div class="ms-muted">{detail}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    # -----------------------------------------------------
    # NAVIGATION
    # -----------------------------------------------------

    st.markdown(
        '<div class="ms-section-title">Explore Milestone</div>',
        unsafe_allow_html=True,
    )

    nav_columns = st.columns(3)

    navigation_items = [
        (
            "Today's Move",
            "Choose a beginner-friendly activity and record your effort.",
            "pages/03_Todays_Move.py",
        ),
        (
            "My Circle",
            "Share progress and build momentum with friends.",
            "pages/04_My_Circle.py",
        ),
        (
            "Your Profile",
            "Set up your preferences and fitness goals.",
            "pages/02_Onboarding.py",
        ),
    ]

    for column, (title, description, page_path) in zip(
        nav_columns,
        navigation_items,
    ):
        with column:
            st.markdown(
                f'<div class="ms-nav-card">'
                f'<div class="ms-nav-title">{title}</div>'
                f'<div class="ms-muted">{description}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

            st.page_link(
                page_path,
                label=f"Open {title}",
            )


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.markdown(
    '<p class="ms-muted" style="text-align:center; margin-top:2rem;">'
    'No pressure, just progress. Every rep moves you forward. 🌱'
    '</p>',
    unsafe_allow_html=True,
)
