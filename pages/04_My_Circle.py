
"""Shared Momentum Circle page for Milestone."""

from __future__ import annotations

import sqlite3
from html import escape


def _apply_styles() -> None:
    from styles.theme import apply_theme
    from styles.global_styles import apply_global_styles
    from styles.component_styles import apply_component_styles
    from styles.responsive import apply_responsive_styles

    apply_theme()
    apply_global_styles()
    apply_component_styles()
    apply_responsive_styles()


def _render_heading(st) -> None:
    st.html(
        """
        <div style="margin-bottom:24px;">
          <div style="color:#B7FF00;font-size:11px;font-weight:800;
                      letter-spacing:1.8px;text-transform:uppercase;
                      margin-bottom:10px;">YOUR COMMUNITY</div>
          <h1 style="color:#F4F7F2;font-family:'Manrope',sans-serif;
                     font-size:30px;font-weight:800;line-height:1.25;
                     margin:0;">Move better together</h1>
          <p style="color:#A4AEA5;font-size:15px;line-height:1.7;
                    margin-top:10px;">
            Small steps add up. Share progress, encourage your Circle,
            and work toward one weekly goal together.
          </p>
        </div>
        """
    )


def _show_notice(st, message: str, *, success: bool = False) -> None:
    if success:
        st.success(message)
    else:
        st.error(message)


def main() -> None:
    import streamlit as st

    from config.settings import load_settings
    from database.schema import initialize_database
    from database.seed_data import (
        DEMO_CIRCLE_ID,
        DEMO_USER_ID,
        seed_demo_data,
    )
    from services.activity_service import ActivityService
    from services.circle_service import CircleService
    from services.user_service import UserService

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

        circle_service = CircleService(
            database_path=settings.database_path
        )
        user_service = UserService(
            database_path=settings.database_path
        )
        activity_service = ActivityService(
            database_path=settings.database_path
        )

    except (sqlite3.Error, OSError) as exc:
        st.error(
            "Milestone could not open its database. "
            "Check the database configuration."
        )
        st.caption(str(exc))
        return

    user_id = st.session_state.get("milestone_user_id")

    if not user_id and settings.demo_mode:
        user_id = DEMO_USER_ID

    _render_heading(st)

    if not user_id:
        st.info(
            "Create your profile before creating or joining a Circle."
        )
        st.page_link(
            "pages/02_Onboarding.py",
            label="Set up your profile",
            icon="🌱",
            width="stretch",
        )
        return

    user = user_service.get_user(user_id)

    if user is None:
        st.warning(
            "Your selected profile could not be found. "
            "Please set it up again."
        )
        st.page_link(
            "pages/02_Onboarding.py",
            label="Open profile setup",
            icon="🌱",
            width="stretch",
        )
        return

    if settings.demo_mode and user_id == DEMO_USER_ID:
        st.caption(
            "DEMO MODE · Circle members and activity records "
            "are fictional."
        )

    selected_circle_id = st.session_state.get(
        "milestone_circle_id"
    )

    if (
        not selected_circle_id
        and settings.demo_mode
        and user_id == DEMO_USER_ID
    ):
        selected_circle_id = DEMO_CIRCLE_ID

    overview = None

    if selected_circle_id:
        try:
            overview = circle_service.get_circle_overview(
                selected_circle_id
            )
        except (LookupError, sqlite3.Error, ValueError) as exc:
            st.warning(f"We couldn't load that Circle: {exc}")
            st.session_state.pop("milestone_circle_id", None)
            selected_circle_id = None

        if overview is None:
            st.session_state.pop("milestone_circle_id", None)
            selected_circle_id = None

    # Create or join a Circle.
    if not selected_circle_id:
        st.markdown("### Start your Circle")

        create_tab, join_tab = st.tabs(
            ["Create a Circle", "Join a Circle"]
        )

        with create_tab:
            with st.form(
                "create_milestone_circle",
                clear_on_submit=True,
            ):
                circle_name = st.text_input(
                    "Circle name",
                    max_chars=60,
                    placeholder="e.g. Weekend Walkers",
                )

                description = st.text_area(
                    "A short description (optional)",
                    max_chars=300,
                    placeholder=(
                        "A friendly space to keep each other moving."
                    ),
                )

                weekly_target = st.number_input(
                    "Shared weekly points goal",
                    min_value=1,
                    max_value=10000,
                    value=50,
                    step=5,
                )

                create_submitted = st.form_submit_button(
                    "Create Circle",
                    type="primary",
                    use_container_width=True,
                )

            if create_submitted:
                try:
                    circle = circle_service.create_circle(
                        user_id,
                        circle_name,
                        description=description,
                        weekly_points_target=int(weekly_target),
                    )

                except (
                    LookupError,
                    TypeError,
                    ValueError,
                    RuntimeError,
                    sqlite3.Error,
                ) as exc:
                    _show_notice(st, str(exc))

                else:
                    st.session_state["milestone_circle_id"] = (
                        circle.id
                    )
                    _show_notice(
                        st,
                        f"'{circle.name}' is ready. "
                        "Share its invite code with your friends.",
                        success=True,
                    )
                    st.rerun()

        with join_tab:
            with st.form(
                "join_milestone_circle",
                clear_on_submit=True,
            ):
                invite_code = st.text_input(
                    "Invite code",
                    max_chars=8,
                    placeholder="Enter the 8-character code",
                )

                join_submitted = st.form_submit_button(
                    "Join Circle",
                    type="primary",
                    use_container_width=True,
                )

            if join_submitted:
                try:
                    member = circle_service.join_circle(
                        user_id,
                        invite_code,
                    )

                except (
                    LookupError,
                    TypeError,
                    ValueError,
                    PermissionError,
                    sqlite3.Error,
                ) as exc:
                    _show_notice(st, str(exc))

                else:
                    st.session_state["milestone_circle_id"] = (
                        member.circle_id
                    )
                    _show_notice(
                        st,
                        "You've joined the Circle. Welcome!",
                        success=True,
                    )
                    st.rerun()

        st.caption(
            "A Circle can have up to 10 active members. "
            "Invite codes are shared by Circle members."
        )
        return

    # Display the selected Circle.
    circle = overview["circle"]
    members = overview["members"]
    progress = overview.get("progress") or {}

    st.markdown(f"## {circle.name}")

    if circle.description:
        st.write(circle.description)

    left, right = st.columns([2, 1])

    with left:
        st.markdown("**Your Circle invite code**")
        st.code(circle.invite_code, language=None)
        st.caption("Share this code with people you want to invite.")

    with right:
        st.metric(
            "Members",
            len(members),
            f"Up to {circle_service.max_members_per_circle}",
        )

    target = circle.weekly_points_target

    points = int(
        progress.get(
            "points_contributed",
            progress.get(
                "total_points",
                progress.get("weekly_points", 0),
            ),
        ) or 0
    )

    contribution_count = int(
        progress.get(
            "contribution_count",
            progress.get(
                "total_contributions",
                progress.get("activity_count", 0),
            ),
        ) or 0
    )

    st.markdown("### This week's shared progress")

    st.progress(
        min(points / target, 1.0) if target > 0 else 0.0
    )

    metric_cols = st.columns(3)

    metric_cols[0].metric("Points contributed", points)
    metric_cols[1].metric("Weekly goal", target)
    metric_cols[2].metric("Contributions", contribution_count)

    st.caption(
        f"Week beginning {progress.get('week_start', 'Monday')}. "
        "Progress is based on activity points members have "
        "chosen to contribute."
    )

    # Circle members.
    st.markdown("### Your Circle members")

    for member in members:
        member_user = user_service.get_user(member.user_id)

        display_name = (
            member_user.display_name
            if member_user
            else "Milestone member"
        )

        role_label = (
            "Owner" if member.role == "owner" else "Member"
        )

        st.markdown(
            f"- **{escape(display_name)}** · {role_label}"
            + (" · You" if member.user_id == user_id else "")
        )

    st.divider()

    # Contribute a completed activity.
    st.markdown("### Contribute a completed activity")

    st.caption(
        "Choose one of your completed activities to add its "
        "earned points to this Circle. Each activity can be "
        "contributed only once."
    )

    try:
        history = activity_service.list_history(
            user_id,
            limit=50,
        )

    except (LookupError, sqlite3.Error) as exc:
        st.error(
            f"We couldn't load your completed activities: {exc}"
        )
        history = []

    if not history:
        st.info(
            "Complete an activity in Today's Move first. "
            "It will appear here."
        )

        st.page_link(
            "pages/03_Todays_Move.py",
            label="Go to Today's Move",
            icon="🏃",
            width="stretch",
        )

    else:
        options = {
            (
                f"{log.activity_name_snapshot} · "
                f"{log.duration_minutes} min · "
                f"+{log.points_earned} pts · "
                f"{log.completed_at}"
            ): log
            for log in history
        }

        with st.form("contribute_activity_to_circle"):
            selected_label = st.selectbox(
                "Completed activity",
                list(options.keys()),
            )

            contribute_submitted = st.form_submit_button(
                "Contribute points",
                type="primary",
                use_container_width=True,
            )

        if contribute_submitted:
            selected_log = options[selected_label]

            try:
                circle_service.record_activity_contribution(
                    circle.id,
                    user_id,
                    selected_log.id,
                )

            except (
                LookupError,
                PermissionError,
                TypeError,
                ValueError,
                sqlite3.Error,
            ) as exc:
                _show_notice(st, str(exc))

            else:
                _show_notice(
                    st,
                    f"Contributed {selected_log.points_earned} "
                    f"points to {circle.name}.",
                    success=True,
                )
                st.rerun()

    st.divider()

    if st.button(
        "Switch Circle",
        use_container_width=True,
    ):
        st.session_state.pop("milestone_circle_id", None)
        st.rerun()


if __name__ == "__main__":
    main()
