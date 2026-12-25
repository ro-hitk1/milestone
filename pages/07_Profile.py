
"""Milestone user profile and preference settings page."""

from __future__ import annotations

import sqlite3

import streamlit as st

from config.settings import load_settings
from database.schema import initialize_database
from services.user_service import UserService


INTEREST_OPTIONS = (
    "walking",
    "stretching",
    "mobility",
    "cycling",
    "yoga",
    "dance",
    "strength",
    "sports",
)

DURATION_OPTIONS = (5, 10, 15, 20, 30, 45, 60, 90, 120, 180)

EXPERIENCE_OPTIONS = ("beginner", "intermediate", "advanced")


def _render_styles() -> None:
    """Apply the shared Milestone theme."""
    from styles.theme import apply_theme
    from styles.global_styles import apply_global_styles
    from styles.component_styles import apply_component_styles
    from styles.responsive import apply_responsive_styles

    apply_theme()
    apply_global_styles()
    apply_component_styles()
    apply_responsive_styles()


def _render_header(is_demo: bool) -> None:
    """Render the profile page heading."""
    st.html(
        """
        <div style="margin-bottom: 24px;">
            <div style="
                color: #B7FF00;
                font-size: 11px;
                font-weight: 800;
                letter-spacing: 1.8px;
                text-transform: uppercase;
                margin-bottom: 10px;
            ">YOUR SPACE</div>
            <h1 style="
                color: #F4F7F2;
                font-family: 'Manrope', sans-serif;
                font-size: 30px;
                font-weight: 800;
                line-height: 1.25;
                margin: 0;
            ">Your profile, your pace.</h1>
            <p style="
                color: #A4AEA5;
                font-size: 15px;
                line-height: 1.7;
                margin-top: 10px;
            ">Manage your preferences and choose a routine
            that feels comfortable for you.</p>
        </div>
        """
    )

    if is_demo:
        st.caption(
            "Demo mode: your profile is stored in the local "
            "Milestone database."
        )


def _load_current_user(user_service: UserService):
    """Retrieve the active user from Streamlit session state."""
    user_id = st.session_state.get("milestone_user_id")

    if not isinstance(user_id, str) or not user_id.strip():
        return None

    user = user_service.get_user(user_id)

    if user is None:
        st.session_state.pop("milestone_user_id", None)
        return None

    return user


def _render_profile_form(user_service: UserService, user) -> None:
    """Render and save editable profile preferences."""
    settings = user_service.ensure_user_settings(user.id)
    current_interests = user_service.get_activity_interests(user.id)

    st.markdown("### Personal details")
    st.caption("These preferences help Milestone make more relevant suggestions.")

    current_duration = min(
        DURATION_OPTIONS,
        key=lambda option: abs(
            option - settings.preferred_activity_duration
        ),
    )

    with st.form("milestone_profile_form", clear_on_submit=False):
        display_name = st.text_input(
            "Display name",
            value=user.display_name,
            max_chars=60,
            help="Use a name or nickname you are comfortable displaying.",
        )

        experience_level = st.selectbox(
            "Fitness experience",
            options=EXPERIENCE_OPTIONS,
            index=EXPERIENCE_OPTIONS.index(user.experience_level),
            format_func=lambda value: value.capitalize(),
        )

        activity_interests = st.multiselect(
            "Activities you enjoy",
            options=INTEREST_OPTIONS,
            default=[
                item for item in current_interests
                if item in INTEREST_OPTIONS
            ],
            format_func=lambda value: value.capitalize(),
            help="You can leave this empty and explore different activities later.",
        )

        st.markdown("### Your weekly rhythm")

        weekly_target = st.slider(
            "Activities per week",
            min_value=1,
            max_value=14,
            value=max(1, min(user.weekly_activity_target, 14)),
            help="A flexible target, not a requirement.",
        )

        preferred_duration = st.select_slider(
            "Preferred activity duration",
            options=DURATION_OPTIONS,
            value=current_duration,
            format_func=lambda value: f"{value} minutes",
        )

        st.markdown("### App preferences")

        notifications_enabled = st.checkbox(
            "Enable in-app notifications",
            value=settings.notifications_enabled,
        )

        ai_history_enabled = st.checkbox(
            "Save my AI Coach conversation history",
            value=settings.ai_history_enabled,
            help=(
                "Optional. Turning this off also deletes "
                "previously stored AI conversation history."
            ),
        )

        st.caption(
            "AI Coach history is optional and disabled by default "
            "for new users."
        )

        submitted = st.form_submit_button(
            "Save changes",
            type="primary",
            width="stretch",
        )

    if submitted:
        try:
            updated_user = user_service.update_profile(
                user.id,
                display_name=display_name,
                experience_level=experience_level,
                activity_interests=activity_interests,
                weekly_activity_target=weekly_target,
            )

            if updated_user is None:
                st.error("Your profile could not be found. Please complete onboarding again.")
                return

            user_service.update_settings(
                user.id,
                notifications_enabled=notifications_enabled,
                preferred_activity_duration=preferred_duration,
            )

            user_service.set_ai_history_enabled(
                user.id,
                ai_history_enabled,
            )

        except (TypeError, ValueError, LookupError) as exc:
            st.error(str(exc))
            return

        except sqlite3.Error:
            st.error(
                "Your changes could not be saved. Please try again."
            )
            return

        st.success("Your profile and preferences have been updated.")
        st.rerun()


def _render_account_information(user) -> None:
    """Display basic account information."""
    st.markdown("### Account information")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            f"""
            <div class="ms-card">
                <div class="ms-card-label">PROFILE CREATED</div>
                <div class="ms-card-value" style="font-size: 1rem;">
                    {user.created_at[:10]}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f"""
            <div class="ms-card">
                <div class="ms-card-label">EXPERIENCE LEVEL</div>
                <div class="ms-card-value" style="font-size: 1rem;">
                    {user.experience_level.capitalize()}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def main() -> None:
    """Render the Milestone profile page."""
    _render_styles()

    settings = load_settings()

    try:
        initialize_database(settings.database_path)
        user_service = UserService(
            database_path=settings.database_path
        )
        user = _load_current_user(user_service)

    except sqlite3.Error:
        st.error(
            "Milestone could not access your profile database. "
            "Please try again."
        )
        return

    _render_header(settings.demo_mode)

    if user is None:
        st.warning(
            "You haven't created a Milestone profile yet. "
            "Complete onboarding to get started."
        )

        st.page_link(
            "pages/02_Onboarding.py",
            label="Create your profile",
            icon="👤",
            width="stretch",
        )
        return

    _render_account_information(user)

    st.divider()

    _render_profile_form(user_service, user)

    st.divider()

    st.markdown("### Keep moving at your own pace")
    st.caption(
        "Your goals are flexible. You can update these settings "
        "whenever your routine changes."
    )

    st.page_link(
        "pages/01_Home.py",
        label="Back to home",
        icon="🏠",
        width="stretch",
    )


if __name__ == "__main__":
    main()
