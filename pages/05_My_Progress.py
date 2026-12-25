
"""Personal progress and activity history page for Milestone."""

from __future__ import annotations

from collections import Counter
from datetime import date, datetime, timedelta
from html import escape
import sqlite3


def _apply_styles() -> None:
    from styles.theme import apply_theme
    from styles.global_styles import apply_global_styles
    from styles.component_styles import apply_component_styles
    from styles.responsive import apply_responsive_styles

    apply_theme()
    apply_global_styles()
    apply_component_styles()
    apply_responsive_styles()


def _parse_date(timestamp: str) -> date:
    """Convert an activity timestamp into a calendar date."""
    normalized = timestamp.strip().replace("Z", "+00:00")
    return datetime.fromisoformat(normalized).date()


def _render_heading(st) -> None:
    st.html(
        """
        <div style="margin-bottom:24px;">
          <div style="color:#B7FF00;font-size:11px;font-weight:800;
                      letter-spacing:1.8px;text-transform:uppercase;
                      margin-bottom:10px;">YOUR JOURNEY</div>
          <h1 style="color:#F4F7F2;font-family:'Manrope',sans-serif;
                     font-size:30px;font-weight:800;line-height:1.25;
                     margin:0;">Every step counts</h1>
          <p style="color:#A4AEA5;font-size:15px;line-height:1.7;
                    margin-top:10px;">
            Look back at what you've accomplished. Progress isn't
            about perfection — it's about showing up.
          </p>
        </div>
        """
    )


def _render_metric(st, label: str, value: object, caption: str) -> None:
    st.markdown(
        f"""
        <div style="
            background:linear-gradient(145deg,#151F16,#0E1410);
            border:1px solid rgba(255,255,255,.09);
            border-radius:16px;
            padding:18px;
            min-height:118px;
        ">
          <div style="color:#A4AEA5;font-size:10px;font-weight:800;
                      letter-spacing:1.2px;">{escape(label.upper())}</div>
          <div style="color:#B7FF00;font-size:29px;font-weight:800;
                      margin-top:9px;">{escape(str(value))}</div>
          <div style="color:#A4AEA5;font-size:12px;margin-top:4px;">
            {escape(caption)}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    import streamlit as st

    from config.settings import load_settings
    from database.repositories import MilestoneRepository
    from database.schema import initialize_database
    from database.seed_data import DEMO_USER_ID, seed_demo_data
    from services.progress_service import ProgressService

    _apply_styles()
    settings = load_settings()

    try:
        initialize_database(settings.database_path)

        if (
            settings.demo_mode
            and not st.session_state.get("milestone_demo_seeded", False)
        ):
            seed_demo_data(settings.database_path)
            st.session_state["milestone_demo_seeded"] = True

        user_id = st.session_state.get("milestone_user_id")

        if not user_id and settings.demo_mode:
            user_id = DEMO_USER_ID

        _render_heading(st)

        if not user_id:
            st.info("Set up your profile to start tracking your progress.")
            st.page_link(
                "pages/02_Onboarding.py",
                label="Set up your profile",
                icon="🌱",
                width="stretch",
            )
            return

        repository = MilestoneRepository(settings.database_path)
        progress_service = ProgressService(repository)

        user = repository.get_user(user_id)

        if user is None:
            st.warning("Your profile could not be found.")
            st.page_link(
                "pages/02_Onboarding.py",
                label="Open profile setup",
                icon="🌱",
                width="stretch",
            )
            return

        if settings.demo_mode and user_id == DEMO_USER_ID:
            st.caption(
                "DEMO MODE · Activity records and profiles are fictional."
            )

        summary = progress_service.get_personal_summary(user_id)

        activity_logs = repository.list_activity_logs(
            user_id,
            limit=100_000,
        )

        # Personal overview.
        st.markdown("### Your progress snapshot")

        metric_columns = st.columns(4)

        metrics = (
            (
                "Momentum points",
                summary["momentum_points_balance"],
                "Your current points balance",
            ),
            (
                "Active days",
                summary["active_days"],
                "Days with logged activity",
            ),
            (
                "Activity minutes",
                summary["total_minutes"],
                "Total minutes recorded",
            ),
            (
                "Completed moves",
                summary["completed_sessions"],
                "Activities completed",
            ),
        )

        for column, metric in zip(metric_columns, metrics):
            with column:
                _render_metric(st, *metric)

        # Weekly progress.
        today = date.today()
        week_start = today - timedelta(days=today.weekday())

        weekly = progress_service.get_weekly_progress(
            user_id,
            week_start,
        )

        st.markdown("### This week's momentum")

        completed = int(weekly.completed_sessions)
        target = int(weekly.target_activities)
        progress_ratio = (
            min(completed / target, 1.0)
            if target > 0
            else 0.0
        )

        st.progress(progress_ratio)

        goal_columns = st.columns(2)

        with goal_columns[0]:
            st.metric(
                "Activities completed",
                completed,
                f"Goal: {target}",
            )

        with goal_columns[1]:
            remaining = max(target - completed, 0)
            st.metric(
                "Activities to goal",
                remaining,
                "You're making progress at your own pace.",
            )

        st.caption(
            f"Week beginning {weekly.period_start}. "
            "Your weekly goal is a personal target, not a competition."
        )

        st.divider()

        # Activity history filter.
        st.markdown("### Your activity history")

        period_options = {
            "Last 7 days": 7,
            "Last 30 days": 30,
            "Last 90 days": 90,
            "All time": None,
        }

        selected_period = st.selectbox(
            "Choose a time period",
            list(period_options.keys()),
        )

        days = period_options[selected_period]
        cutoff = today - timedelta(days=days - 1) if days else None

        valid_logs = []

        for log in activity_logs:
            try:
                log_date = _parse_date(log.completed_at)
            except (TypeError, ValueError, AttributeError):
                continue

            if cutoff is None or log_date >= cutoff:
                valid_logs.append((log_date, log))

        valid_logs.sort(
            key=lambda item: (item[0], item[1].completed_at),
            reverse=True,
        )

        if not valid_logs:
            st.info(
                "No activities in this period yet. "
                "Your next small move can start a new chapter."
            )
            st.page_link(
                "pages/03_Todays_Move.py",
                label="Find today's move",
                icon="🏃",
                width="stretch",
            )
            return

        # Activity trend.
        daily_counts = Counter(
            log_date for log_date, _ in valid_logs
        )

        chart_start = cutoff or min(daily_counts)
        chart_end = today

        chart_data = {
            (chart_start + timedelta(days=offset)).strftime("%d %b"): (
                daily_counts.get(
                    chart_start + timedelta(days=offset),
                    0,
                )
            )
            for offset in range((chart_end - chart_start).days + 1)
        }

        st.markdown("#### Your activity rhythm")
        st.caption(
            "Number of completed activities recorded per day."
        )
        st.bar_chart(
            chart_data,
            y_label="Activities",
            color="#B7FF00",
        )

        # Activity totals for selected period.
        total_sessions = len(valid_logs)
        total_minutes = sum(
            int(log.duration_minutes) for _, log in valid_logs
        )
        total_points = sum(
            int(log.points_earned) for _, log in valid_logs
        )

        period_columns = st.columns(3)

        period_columns[0].metric(
            "Sessions",
            total_sessions,
        )
        period_columns[1].metric(
            "Minutes",
            total_minutes,
        )
        period_columns[2].metric(
            "Points earned",
            total_points,
        )

        st.divider()

        # Individual activity records.
        st.markdown("#### Completed moves")

        for log_date, log in valid_logs:
            with st.container(border=True):
                activity_name = escape(
                    str(log.activity_name_snapshot)
                )

                st.markdown(f"**{activity_name}**")

                details = (
                    f"{log_date.strftime('%d %b %Y')} · "
                    f"{log.duration_minutes} min · "
                    f"+{log.points_earned} points"
                )

                st.caption(details)

        st.divider()

        st.caption(
            "Milestone celebrates consistency, not intensity. "
            "Rest days are part of a sustainable routine."
        )

    except (sqlite3.Error, OSError, ValueError, TypeError) as exc:
        st.error(
            "We couldn't load your progress right now. "
            "Please check your database and try again."
        )
        st.caption(str(exc))


if __name__ == "__main__":
    main()
