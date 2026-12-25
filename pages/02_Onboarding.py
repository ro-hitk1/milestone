
"""Beginner-first onboarding and profile preferences for Milestone."""

from __future__ import annotations

import sqlite3
from html import escape
from typing import Sequence

from database.models import User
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

DEFAULT_WEEKLY_TARGET = 3
DEFAULT_DURATION_MINUTES = 10


def save_onboarding_profile(
    user_service: UserService,
    *,
    display_name: str,
    experience_level: str,
    activity_interests: Sequence[str],
    weekly_activity_target: int,
    preferred_activity_duration: int,
    notifications_enabled: bool,
    ai_history_enabled: bool,
    user_id: str | None = None,
) -> User:
    """Create or update a profile and save its preferences.

    AI conversation history is opt-in. Disabling it also clears any
    previously stored AI conversation messages.
    """
    if not isinstance(user_service, UserService):
        raise TypeError("user_service must be a UserService instance")

    if not isinstance(notifications_enabled, bool):
        raise TypeError("notifications_enabled must be a boolean")

    if not isinstance(ai_history_enabled, bool):
        raise TypeError("ai_history_enabled must be a boolean")

    if (
        isinstance(preferred_activity_duration, bool)
        or not isinstance(preferred_activity_duration, int)
    ):
        raise TypeError(
            "preferred_activity_duration must be an integer"
        )

    if not 1 <= preferred_activity_duration <= 180:
        raise ValueError(
            "preferred_activity_duration must be between 1 and 180"
        )

    if user_id is None:
        user = user_service.create_user(
            display_name,
            experience_level=experience_level,
            activity_interests=activity_interests,
            weekly_activity_target=weekly_activity_target,
        )
        active_user_id = user.id

    else:
        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("user_id must be a non-empty string")

        updated_user = user_service.update_profile(
            user_id,
            display_name=display_name,
            experience_level=experience_level,
            activity_interests=activity_interests,
            weekly_activity_target=weekly_activity_target,
        )

        if updated_user is None:
            raise LookupError(f"User {user_id!r} does not exist")

        user = updated_user
        active_user_id = updated_user.id

    user_service.set_ai_history_enabled(
        active_user_id,
        ai_history_enabled,
    )

    user_service.update_settings(
        active_user_id,
        notifications_enabled=notifications_enabled,
        preferred_activity_duration=preferred_activity_duration,
    )

    return user


def _render_styles() -> None:
    """Apply shared Milestone styling."""
    from styles.theme import apply_theme
    from styles.global_styles import apply_global_styles
    from styles.component_styles import apply_component_styles
    from styles.responsive import apply_responsive_styles

    apply_theme()
    apply_global_styles()
    apply_component_styles()
    apply_responsive_styles()


def main() -> None:
    """Render the onboarding and profile-preferences screen."""
    import streamlit as st

    from config.settings import load_settings
    from database.schema import initialize_database

    _render_styles()

    settings = load_settings()

    try:
        initialize_database(settings.database_path)

        user_service = UserService(
            database_path=settings.database_path
        )

    except sqlite3.Error:
        st.error(
            "Milestone could not open its local database. "
            "Please check the database file and try again."
        )
        return

    current_user_id = st.session_state.get("milestone_user_id")
    current_user = None
    current_settings = None
    current_interests: tuple[str, ...] = ()

    if isinstance(current_user_id, str) and current_user_id.strip():
        current_user = user_service.get_user(current_user_id)

        if current_user is not None:
            current_settings = user_service.ensure_user_settings(
                current_user.id
            )

            current_interests = user_service.get_activity_interests(
                current_user.id
            )
        else:
            st.session_state.pop("milestone_user_id", None)
            current_user_id = None

    is_editing = current_user is not None

    page_title = (
        "Make Milestone yours"
        if not is_editing
        else "Your profile, your pace"
    )
    page_description = (
        "Tell us what feels manageable. There is no perfect "
        "starting point, and you can change these preferences "
        "whenever you like."
    )

    # Render the heading as HTML directly. Do not pass multiline HTML
    # through st.markdown(), which can display it as a code block.
    st.html(
        f"""
        <div style="margin-bottom: 24px;">
            <div style="
                color: #B7FF00;
                font-size: 11px;
                font-weight: 800;
                letter-spacing: 1.8px;
                text-transform: uppercase;
                margin-bottom: 10px;
            ">{escape("GETTING STARTED")}</div>
            <h1 style="
                color: #F4F7F2;
                font-family: 'Manrope', sans-serif;
                font-size: 30px;
                font-weight: 800;
                line-height: 1.25;
                margin: 0;
            ">{escape(page_title)}</h1>
            <p style="
                color: #A4AEA5;
                font-size: 15px;
                line-height: 1.7;
                margin-top: 10px;
            ">{escape(page_description)}</p>
        </div>
        """
    )

    if settings.demo_mode:
        st.caption(
            "You can create your own demo profile. Sample demo "
            "users remain separate from your profile."
        )

    st.markdown("### A little about you")

    experience_options = [
        "beginner",
        "intermediate",
        "advanced",
    ]

    current_experience = (
        current_user.experience_level
        if current_user
        else "beginner"
    )

    current_experience_index = experience_options.index(
        current_experience
    )

    current_target = (
        current_user.weekly_activity_target
        if current_user
        else DEFAULT_WEEKLY_TARGET
    )

    current_duration = (
        current_settings.preferred_activity_duration
        if current_settings
        else DEFAULT_DURATION_MINUTES
    )

    selected_duration = min(
        DURATION_OPTIONS,
        key=lambda option: abs(option - current_duration),
    )

    current_notifications = (
        current_settings.notifications_enabled
        if current_settings
        else True
    )

    current_ai_history = (
        current_settings.ai_history_enabled
        if current_settings
        else False
    )

    with st.form(
        "milestone_onboarding_form",
        clear_on_submit=False,
    ):
        display_name = st.text_input(
            "What should we call you?",
            value=current_user.display_name if current_user else "",
            max_chars=60,
            placeholder="Your first name or nickname",
            help="Use a name or nickname you are comfortable displaying.",
        )

        experience_level = st.selectbox(
            "How would you describe your current activity experience?",
            options=experience_options,
            index=current_experience_index,
            format_func=lambda value: value.capitalize(),
            help=(
                "This helps us keep activity suggestions appropriate "
                "to your starting point."
            ),
        )

        activity_interests = st.multiselect(
            "What kinds of movement interest you?",
            options=INTEREST_OPTIONS,
            default=[
                interest
                for interest in current_interests
                if interest in INTEREST_OPTIONS
            ],
            format_func=lambda value: value.capitalize(),
            help=(
                "Choose one or more. You can leave this empty "
                "and explore later."
            ),
        )

        st.markdown("### Set a comfortable rhythm")

        weekly_activity_target = st.slider(
            "How many activities would you like to aim for each week?",
            min_value=1,
            max_value=14,
            value=max(1, min(current_target, 14)),
            help="This is a flexible personal goal, not a requirement.",
        )

        preferred_activity_duration = st.select_slider(
            "How much time would you usually like an activity to take?",
            options=DURATION_OPTIONS,
            value=selected_duration,
            format_func=lambda value: f"{value} minutes",
        )

        st.markdown("### Your preferences")

        notifications_enabled = st.checkbox(
            "Enable in-app notifications",
            value=current_notifications,
        )

        ai_history_enabled = st.checkbox(
            "Save my AI Coach conversation history",
            value=current_ai_history,
            help=(
                "Optional and off by default. When disabled, "
                "saved AI Coach conversation history is deleted."
            ),
        )

        st.caption(
            "AI Coach history is off by default. "
            "You can change this preference later in Profile settings."
        )

        submitted = st.form_submit_button(
            "Save my profile"
            if not is_editing
            else "Save my preferences",
            type="primary",
        )

    if submitted:
        try:
            user = save_onboarding_profile(
                user_service,
                display_name=display_name,
                experience_level=experience_level,
                activity_interests=activity_interests,
                weekly_activity_target=weekly_activity_target,
                preferred_activity_duration=preferred_activity_duration,
                notifications_enabled=notifications_enabled,
                ai_history_enabled=ai_history_enabled,
                user_id=(
                    current_user.id if current_user else None
                ),
            )

        except (TypeError, ValueError, LookupError) as exc:
            st.error(str(exc))

        except sqlite3.Error:
            st.error(
                "Your profile could not be saved. Please try again."
            )

        else:
            st.session_state["milestone_user_id"] = user.id

            st.success(
                f"Your profile is saved, {user.display_name}. "
                "You can change your preferences any time."
            )

            st.page_link(
                "pages/01_Home.py",
                label="Go to my Milestone home",
                icon="🏠",
                width="stretch",
            )

    st.divider()

    st.caption(
        "No pressure, just progress. Your goals can change as you do."
    )


if __name__ == "__main__":
    main()
