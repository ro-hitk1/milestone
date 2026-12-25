
"""Data-driven Milestone home dashboard Streamlit page.

This page reads persisted user activity, progress, recommendation, and Circle
records. Demo data is seeded only in demo mode and once per Streamlit session.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any, Iterable

from database.models import ActivityLog
from database.repositories import MilestoneRepository
from services.circle_service import CircleService
from services.progress_service import ProgressReport, ProgressService
from services.recommendation_service import (
    ActivityRecommendation,
    RecommendationService,
)


def _parse_activity_date(timestamp: str) -> date:
    """Extract the date from an ISO timestamp stored on an activity log."""
    if not isinstance(timestamp, str) or not timestamp.strip():
        raise ValueError("Activity timestamp must be a non-empty string")

    normalized = timestamp.strip().replace("Z", "+00:00")

    try:
        return datetime.fromisoformat(normalized).date()
    except ValueError as exc:
        raise ValueError(
            f"Invalid activity timestamp: {timestamp!r}"
        ) from exc


def calculate_streaks(
    activity_logs: Iterable[ActivityLog],
    *,
    reference_date: date | None = None,
) -> dict[str, int]:
    """Calculate current and best consecutive active-day counts.

    The current count includes today when active. When today has no logged
    activity, yesterday is checked before the streak is considered inactive.
    This avoids showing a broken streak early in a day.
    """
    if reference_date is None:
        reference_date = date.today()
    elif isinstance(reference_date, datetime) or not isinstance(
        reference_date, date
    ):
        raise TypeError("reference_date must be a date or None")

    active_dates: set[date] = set()

    for log in activity_logs:
        if not isinstance(log, ActivityLog):
            raise TypeError(
                "activity_logs must contain ActivityLog objects"
            )

        active_dates.add(_parse_activity_date(log.completed_at))

    if not active_dates:
        return {
            "current_streak_days": 0,
            "best_streak_days": 0,
        }

    cursor = reference_date

    if cursor not in active_dates:
        cursor -= timedelta(days=1)

    current_streak = 0

    while cursor in active_dates:
        current_streak += 1
        cursor -= timedelta(days=1)

    best_streak = 0
    running_streak = 0
    previous_day: date | None = None

    for active_day in sorted(active_dates):
        if (
            previous_day is not None
            and active_day == previous_day + timedelta(days=1)
        ):
            running_streak += 1
        else:
            running_streak = 1

        best_streak = max(best_streak, running_streak)
        previous_day = active_day

    return {
        "current_streak_days": current_streak,
        "best_streak_days": best_streak,
    }


def build_dashboard_snapshot(
    repository: MilestoneRepository,
    user_id: str,
    *,
    circle_id: str | None = None,
    reference_date: date | None = None,
) -> dict[str, Any]:
    """Load all data required by the home dashboard from SQLite."""
    if not isinstance(repository, MilestoneRepository):
        raise TypeError(
            "repository must be a MilestoneRepository"
        )

    if not isinstance(user_id, str) or not user_id.strip():
        raise ValueError("user_id must be a non-empty string")

    if circle_id is not None and (
        not isinstance(circle_id, str) or not circle_id.strip()
    ):
        raise ValueError(
            "circle_id must be a non-empty string or None"
        )

    if reference_date is None:
        reference_date = date.today()
    elif isinstance(reference_date, datetime) or not isinstance(
        reference_date, date
    ):
        raise TypeError("reference_date must be a date or None")

    user = repository.get_user(user_id.strip())

    if user is None:
        raise LookupError(
            f"User {user_id!r} does not exist"
        )

    week_start = reference_date - timedelta(
        days=reference_date.weekday()
    )

    progress_service = ProgressService(repository)
    recommendation_service = RecommendationService(repository)

    weekly_progress: ProgressReport = (
        progress_service.get_weekly_progress(
            user.id,
            week_start,
        )
    )

    personal_summary = progress_service.get_personal_summary(
        user.id
    )

    activity_logs = repository.list_activity_logs(
        user.id,
        limit=100_000,
    )

    streaks = calculate_streaks(
        activity_logs,
        reference_date=reference_date,
    )

    recommendation: ActivityRecommendation | None = (
        recommendation_service.get_daily_recommendation(
            user.id
        )
    )

    circle_overview: dict[str, object] | None = None

    if circle_id is not None:
        circle_overview = CircleService(
            repository
        ).get_circle_overview(
            circle_id.strip(),
            reference_date=reference_date,
        )

    return {
        "user": user,
        "weekly_progress": weekly_progress,
        "personal_summary": personal_summary,
        "streaks": streaks,
        "recommendation": recommendation,
        "circle_overview": circle_overview,
        "recent_activity_logs": activity_logs[:5],
    }


def _render_page_styles(st: Any) -> None:
    """Apply the shared Milestone theme and page-header styles."""
    from styles.theme import apply_theme
    from styles.global_styles import apply_global_styles
    from styles.component_styles import apply_component_styles
    from styles.responsive import apply_responsive_styles

    apply_theme()
    apply_global_styles()
    apply_component_styles()
    apply_responsive_styles()

    st.markdown(
        """
        <style>
        .ms-eyebrow {
            color: #B7FF00;
            font-size: .74rem;
            font-weight: 800;
            letter-spacing: .13em;
            text-transform: uppercase;
        }
        .ms-heading {
            color: #F4F7F2;
            font-size: clamp(2rem, 4vw, 3rem);
            font-weight: 800;
            letter-spacing: -.05em;
            line-height: 1.15;
            margin: .35rem 0 .55rem;
        }
        .ms-subheading {
            color: #A4AEA5;
            font-size: .94rem;
            line-height: 1.7;
            margin-bottom: 1.2rem;
            max-width: 720px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    """Render the data-driven Milestone home dashboard."""
    import streamlit as st

    from components.activity_card import build_activity_card_html
    from components.circle_card import render_circle_card
    from components.empty_states import render_empty_state
    from components.encouragement import render_encouragement
    from components.progress_card import render_progress_card
    from components.streak_card import render_streak_card
    from components.weekly_goal import render_weekly_goal
    from config.settings import load_settings
    from database.seed_data import (
        DEMO_CIRCLE_ID,
        DEMO_USER_ID,
        seed_demo_data,
    )

    _render_page_styles(st)

    settings = load_settings()

    # Seed fictional demo data once per Streamlit session.
    if (
        settings.demo_mode
        and not st.session_state.get(
            "milestone_demo_seeded",
            False,
        )
    ):
        seed_demo_data(settings.database_path)
        st.session_state["milestone_demo_seeded"] = True

    user_id = st.session_state.get("milestone_user_id")

    if not user_id and settings.demo_mode:
        user_id = DEMO_USER_ID

    # Render this block with st.html, not st.markdown.
    # st.html bypasses Markdown's code-block parsing for multiline HTML.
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
            ">
                MILESTONE HOME
            </div>

            <h1 style="
                color: #F4F7F2;
                font-family: 'Manrope', sans-serif;
                font-size: 30px;
                font-weight: 800;
                line-height: 1.25;
                margin: 0;
            ">
                Your progress, your pace
            </h1>

            <p style="
                color: #A4AEA5;
                font-size: 15px;
                line-height: 1.7;
                margin-top: 10px;
            ">
                Small actions count. See what you've done and choose
                one manageable next step.
            </p>
        </div>
        """
    )

    if not user_id:
        render_empty_state(
            title="Let's get started",
            description=(
                "Set up your profile to see your activity, weekly goals, "
                "and progress in one place."
            ),
            icon="🌱",
            eyebrow="YOUR FIRST STEP",
        )

        st.page_link(
            "pages/02_Onboarding.py",
            label="Set up your profile",
            icon="🌱",
            width="stretch",
        )
        return

    repository = MilestoneRepository(settings.database_path)

    circle_id = (
        st.session_state.get("milestone_circle_id")
        or (
            DEMO_CIRCLE_ID
            if user_id == DEMO_USER_ID
            else None
        )
    )

    try:
        snapshot = build_dashboard_snapshot(
            repository,
            user_id,
            circle_id=circle_id,
        )
    except LookupError:
        st.warning(
            "Your profile could not be found. "
            "Please complete onboarding again."
        )
        st.page_link(
            "pages/02_Onboarding.py",
            label="Open onboarding",
            icon="🌱",
            width="stretch",
        )
        return

    user = snapshot["user"]
    weekly: ProgressReport = snapshot["weekly_progress"]
    summary = snapshot["personal_summary"]
    streaks = snapshot["streaks"]
    recommendation = snapshot["recommendation"]
    circle_overview = snapshot["circle_overview"]

    if settings.demo_mode and user_id == DEMO_USER_ID:
        st.caption(
            "DEMO MODE · Using fictional sample profiles "
            "and activity records."
        )

    hour = datetime.now().hour

    greeting = (
        "Good morning"
        if hour < 12
        else "Good afternoon"
        if hour < 18
        else "Good evening"
    )

    st.subheader(f"{greeting}, {user.display_name} 👋")

    render_encouragement("gentle")

    # Personal progress metrics.
    st.markdown(
        '<div class="ms-global-section-title">'
        'Your progress snapshot</div>',
        unsafe_allow_html=True,
    )

    metric_columns = st.columns(4)

    metric_data = (
        (
            "MOMENTUM POINTS",
            summary["momentum_points_balance"],
            "Your points balance",
        ),
        (
            "ACTIVE DAYS",
            summary["active_days"],
            "Days with logged activity",
        ),
        (
            "ACTIVITY MINUTES",
            summary["total_minutes"],
            "Minutes recorded",
        ),
        (
            "COMPLETED MOVES",
            summary["completed_sessions"],
            "Activities completed",
        ),
    )

    for column, (label, value, caption) in zip(
        metric_columns,
        metric_data,
    ):
        with column:
            render_progress_card(
                label=label,
                value=value,
                caption=caption,
            )

    # Weekly target and personal consistency.
    st.markdown(
        '<div class="ms-global-section-title">'
        'This week</div>',
        unsafe_allow_html=True,
    )

    goal_columns = st.columns([1.35, 1])

    with goal_columns[0]:
        render_weekly_goal(
            completed=weekly.completed_sessions,
            target=weekly.target_activities,
            unit_label="activities",
            title="Your weekly activity goal",
            description=(
                "Your goal is personal. "
                "Move at a pace that works for you."
            ),
            period_label=f"WEEK OF {weekly.period_start}",
        )

    with goal_columns[1]:
        render_streak_card(
            current_streak_days=streaks["current_streak_days"],
            best_streak_days=streaks["best_streak_days"],
        )

    # Personalized activity suggestion and social Circle.
    st.markdown(
        '<div class="ms-global-section-title">'
        'Your next small move</div>',
        unsafe_allow_html=True,
    )

    left_column, right_column = st.columns(
        [1.15, 1],
        gap="large",
    )

    with left_column:
        if recommendation is None:
            render_empty_state(
                title="No activity matches yet",
                description=(
                    "The activity library may need more options, "
                    "or your preferences may need adjusting."
                ),
                icon="🚶",
                eyebrow="ACTIVITY SUGGESTION",
            )
        else:
            activity = recommendation.activity

            st.markdown(
                build_activity_card_html(
                    name=activity.name,
                    description=(
                        recommendation.reason
                        + " "
                        + activity.description
                    ).strip(),
                    duration_minutes=activity.duration_minutes,
                    difficulty=activity.difficulty.title(),
                    points=activity.base_points,
                ),
                unsafe_allow_html=True,
            )

            st.page_link(
                "pages/03_Todays_Move.py",
                label="Explore today's move",
                icon="🏃",
                width="stretch",
            )

    with right_column:
        if circle_overview is None:
            render_empty_state(
                title="Your circle is waiting",
                description=(
                    "Create a small group or join friends to work "
                    "toward a shared weekly goal."
                ),
                icon="👥",
                eyebrow="MOMENTUM CIRCLE",
            )
        else:
            circle = circle_overview["circle"]
            progress = circle_overview["progress"]

            if progress is not None:
                render_circle_card(
                    circle_name=circle.name,
                    description=circle.description,
                    member_count=progress["member_count"],
                    completed_points=progress["completed_points"],
                    weekly_target=progress["weekly_target"],
                )
            else:
                render_empty_state(
                    title="Circle progress unavailable",
                    description=(
                        "Your shared goal will appear here "
                        "when data is available."
                    ),
                    icon="👥",
                )

        st.page_link(
            "pages/04_My_Circle.py",
            label="Open My Circle",
            icon="👥",
            width="stretch",
        )

    # Recent activity history.
    st.markdown(
        '<div class="ms-global-section-title">'
        'Recent activity</div>',
        unsafe_allow_html=True,
    )

    recent_logs = snapshot["recent_activity_logs"]

    if not recent_logs:
        render_empty_state(
            title="Your activity history starts here",
            description=(
                "Complete one small move and it will appear here."
            ),
            icon="📝",
            eyebrow="NO ACTIVITY LOGGED YET",
        )
    else:
        for log in recent_logs:
            with st.container(border=True):
                row_columns = st.columns([3, 1, 1])

                with row_columns[0]:
                    st.write(log.activity_name_snapshot)
                    st.caption(log.completed_at)

                with row_columns[1]:
                    st.markdown(f"**{log.duration_minutes} min**")

                with row_columns[2]:
                    st.markdown(f"**+{log.points_earned} pts**")

    st.caption(
        "Milestone · No pressure, just progress. "
        "Every rep moves you forward."
    )


if __name__ == "__main__":
    main()
