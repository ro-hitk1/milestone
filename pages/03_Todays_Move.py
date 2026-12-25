
"""Today's Move: activity discovery and completion screen for Milestone."""

from __future__ import annotations

import sqlite3
from html import escape
from typing import Sequence
from uuid import uuid4

from database.models import Activity
from services.activity_service import ActivityService


MAX_ACTIVITY_DURATION = 180

DIFFICULTY_OPTIONS = (
    "beginner",
    "intermediate",
    "advanced",
)

TIME_OPTIONS: tuple[int | None, ...] = (
    None, 5, 10, 15, 20, 30, 45, 60, 90
)


def filter_activities(
    activities: Sequence[Activity],
    *,
    category: str | None = None,
    difficulty: str | None = None,
    max_duration_minutes: int | None = None,
) -> list[Activity]:
    """Filter active activities by category, difficulty, and duration.

    This function is independent of Streamlit, making its filtering logic
    easy to test.
    """
    if isinstance(activities, (str, bytes)) or not isinstance(
        activities, Sequence
    ):
        raise TypeError("activities must be a sequence of Activity objects")

    for activity in activities:
        if not isinstance(activity, Activity):
            raise TypeError(
                "every item in activities must be an Activity"
            )

    if category is not None:
        if not isinstance(category, str):
            raise TypeError("category must be a string or None")
        category = category.strip() or None

    if difficulty is not None:
        if not isinstance(difficulty, str):
            raise TypeError("difficulty must be a string or None")

        difficulty = difficulty.strip().lower() or None

        if difficulty not in DIFFICULTY_OPTIONS and difficulty is not None:
            raise ValueError(
                "difficulty must be beginner, intermediate, or advanced"
            )

    if max_duration_minutes is not None:
        if isinstance(max_duration_minutes, bool) or not isinstance(
            max_duration_minutes, int
        ):
            raise TypeError(
                "max_duration_minutes must be an integer or None"
            )

        if not 1 <= max_duration_minutes <= MAX_ACTIVITY_DURATION:
            raise ValueError(
                f"max_duration_minutes must be between 1 and "
                f"{MAX_ACTIVITY_DURATION}"
            )

    filtered = [
        activity
        for activity in activities
        if activity.is_active
        and (category is None or activity.category == category)
        and (
            difficulty is None
            or activity.difficulty == difficulty
        )
        and (
            max_duration_minutes is None
            or activity.duration_minutes <= max_duration_minutes
        )
    ]

    return sorted(
        filtered,
        key=lambda activity: (
            activity.duration_minutes,
            activity.name.casefold(),
            activity.id,
        ),
    )


def _apply_page_styles(st) -> None:
    """Apply shared Milestone styling."""
    from styles.theme import apply_theme
    from styles.global_styles import apply_global_styles
    from styles.component_styles import apply_component_styles
    from styles.responsive import apply_responsive_styles

    apply_theme()
    apply_global_styles()
    apply_component_styles()
    apply_responsive_styles()


def _render_filters(
    st,
    activities: Sequence[Activity],
    experience_level: str,
) -> tuple[str | None, str | None, int | None]:
    """Display the activity filters and return their selected values."""
    categories = sorted(
        {activity.category for activity in activities},
        key=str.casefold,
    )

    category_column, difficulty_column, time_column = st.columns(3)

    with category_column:
        category_options = ["All categories"] + categories

        selected_category = st.selectbox(
            "Activity type",
            options=category_options,
            index=0,
            key="move_category_filter",
        )

    with difficulty_column:
        difficulty_options = ["All levels", *DIFFICULTY_OPTIONS]

        default_difficulty_index = (
            difficulty_options.index(experience_level)
            if experience_level in DIFFICULTY_OPTIONS
            else 1
        )

        selected_difficulty = st.selectbox(
            "Difficulty",
            options=difficulty_options,
            index=default_difficulty_index,
            format_func=lambda value: (
                value.title()
                if value != "All levels"
                else value
            ),
            key="move_difficulty_filter",
        )

    with time_column:
        selected_time = st.selectbox(
            "Available time",
            options=TIME_OPTIONS,
            format_func=lambda value: (
                "Any duration"
                if value is None
                else f"{value} minutes or less"
            ),
            key="move_time_filter",
        )

    return (
        None if selected_category == "All categories"
        else selected_category,
        None if selected_difficulty == "All levels"
        else selected_difficulty,
        selected_time,
    )


def _render_activity(
    st,
    activity: Activity,
    user_id: str,
    service: ActivityService,
) -> None:
    """Render one activity and its completion form."""
    from components.activity_card import build_activity_card_html

    with st.container(border=True):
        st.markdown(
            build_activity_card_html(
                name=activity.name,
                description=activity.description,
                duration_minutes=activity.duration_minutes,
                difficulty=activity.difficulty.title(),
                points=activity.base_points,
            ),
            unsafe_allow_html=True,
        )

        st.markdown(
            "Mark this activity complete after you've finished it. "
            "Your activity duration will be recorded separately from "
            "its predefined Momentum Points reward."
        )

        with st.form(
            key=f"complete_activity_form_{activity.id}",
            clear_on_submit=True,
        ):
            actual_duration = st.number_input(
                "Minutes completed",
                min_value=1,
                max_value=MAX_ACTIVITY_DURATION,
                value=activity.duration_minutes,
                step=1,
                key=f"actual_duration_{activity.id}",
            )

            notes = st.text_input(
                "Optional note",
                max_chars=500,
                placeholder="How did it feel?",
                key=f"activity_notes_{activity.id}",
            )

            submitted = st.form_submit_button(
                f"Mark complete · +{activity.base_points} points",
                type="primary",
                use_container_width=True,
            )

        if submitted:
            try:
                completed_log = service.complete_activity(
                    user_id,
                    activity.id,
                    duration_minutes=actual_duration,
                    notes=notes,
                    completion_id=str(uuid4()),
                )

            except LookupError as exc:
                st.error(str(exc))

            except (TypeError, ValueError) as exc:
                st.error(str(exc))

            except sqlite3.Error:
                st.error(
                    "We couldn't save your activity. "
                    "Please try again."
                )

            else:
                st.success(
                    f"{completed_log.activity_name_snapshot} completed! "
                    f"You earned {completed_log.points_earned} "
                    "Momentum Points. Every rep moves you forward."
                )


def main() -> None:
    """Render the Today's Move activity library and completion workflow."""
    import streamlit as st

    from components.empty_states import render_empty_state
    from components.encouragement import render_encouragement
    from config.settings import load_settings
    from database.seed_data import DEMO_USER_ID, seed_demo_data
    from database.schema import initialize_database

    _apply_page_styles(st)

    settings = load_settings()

    try:
        initialize_database(settings.database_path)

        if (
            settings.demo_mode
            and not st.session_state.get(
                "milestone_demo_seeded",
                False,
            )
        ):
            seed_demo_data(settings.database_path)
            st.session_state["milestone_demo_seeded"] = True

        service = ActivityService(
            database_path=settings.database_path
        )

    except sqlite3.Error:
        st.error(
            "Milestone could not access the activity database. "
            "Please check your database configuration."
        )
        return

    user_id = st.session_state.get("milestone_user_id")

    if not user_id and settings.demo_mode:
        user_id = DEMO_USER_ID

    page_title = "Find your next move"
    page_description = (
        "Choose something that fits your day. "
        "Five minutes counts just as much as twenty."
    )

    # Render the heading as HTML directly to avoid Markdown code-block parsing.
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
            ">{escape("TODAY'S MOVE")}</div>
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

    if not user_id:
        render_empty_state(
            title="Your journey starts here",
            description=(
                "Create your profile to discover activities "
                "based on your preferences."
            ),
            icon="🌱",
        )

        st.page_link(
            "pages/02_Onboarding.py",
            label="Set up your profile",
            icon="🌱",
            width="stretch",
        )
        return

    from services.user_service import UserService

    user_service = UserService(
        database_path=settings.database_path
    )

    try:
        user = user_service.get_user(user_id)

        if user is None:
            raise LookupError("Your selected profile no longer exists.")

        all_activities = service.list_activities(
            active_only=True
        )

    except LookupError as exc:
        st.warning(str(exc))
        st.page_link(
            "pages/02_Onboarding.py",
            label="Open your profile setup",
            icon="🌱",
            width="stretch",
        )
        return

    except sqlite3.Error:
        st.error("We couldn't retrieve your activity library.")
        return

    if settings.demo_mode and user_id == DEMO_USER_ID:
        st.caption(
            "DEMO MODE · Activities and sample profiles use fictional data."
        )

    render_encouragement("gentle")

    st.markdown(
        '<div class="ms-global-section-title">'
        'Choose what feels right today</div>',
        unsafe_allow_html=True,
    )

    selected_category, selected_difficulty, selected_time = (
        _render_filters(
            st,
            all_activities,
            user.experience_level,
        )
    )

    try:
        visible_activities = filter_activities(
            all_activities,
            category=selected_category,
            difficulty=selected_difficulty,
            max_duration_minutes=selected_time,
        )

    except (TypeError, ValueError) as exc:
        st.error(f"Invalid activity filter: {exc}")
        return

    st.caption(
        f"{len(visible_activities)} activities available"
    )

    if not visible_activities:
        render_empty_state(
            title="No activities match these filters",
            description=(
                "Try a different activity type, difficulty level, "
                "or time limit."
            ),
            icon="🔎",
            eyebrow="TRY ANOTHER FILTER",
        )
    else:
        for activity in visible_activities:
            _render_activity(
                st,
                activity,
                user_id,
                service,
            )

    st.divider()

    st.markdown(
        '<div class="ms-global-section-title">'
        'Your recent moves</div>',
        unsafe_allow_html=True,
    )

    try:
        recent_logs = service.list_history(
            user_id,
            limit=5,
        )

    except (LookupError, sqlite3.Error):
        st.error("We couldn't load your recent activity.")
        return

    if not recent_logs:
        render_empty_state(
            title="No activities recorded yet",
            description=(
                "Complete one small activity and your progress "
                "will begin appearing here."
            ),
            icon="📝",
            eyebrow="YOUR ACTIVITY HISTORY",
        )
    else:
        for log in recent_logs:
            with st.container(border=True):
                activity_column, duration_column, points_column = (
                    st.columns([3, 1, 1])
                )

                with activity_column:
                    st.markdown(
                        f"**{log.activity_name_snapshot}**"
                    )
                    st.caption(log.completed_at)

                with duration_column:
                    st.markdown(f"**{log.duration_minutes} min**")

                with points_column:
                    st.markdown(f"**+{log.points_earned} pts**")

    st.caption(
        "Activity completion is self-reported in this prototype. "
        "Choose an achievable activity and record it honestly."
    )


if __name__ == "__main__":
    main()
