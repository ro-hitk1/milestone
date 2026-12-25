
import streamlit as st
import html


def render_page_header(
    title="Milestone",
    subtitle="",
    icon="",
    eyebrow="",
    badge=None,
    align="left",
):
    """Render a consistent Milestone page header."""

    title = html.escape(str(title))
    subtitle = html.escape(str(subtitle or ""))
    icon = html.escape(str(icon or ""))
    eyebrow = html.escape(str(eyebrow or ""))
    badge = html.escape(str(badge)) if badge else ""

    if align not in ("left", "center", "right"):
        align = "left"

    eyebrow_html = ""
    if eyebrow:
        eyebrow_html = f"""
        <div style="
            color: #B7FF00;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.8px;
            text-transform: uppercase;
            margin-bottom: 8px;
        ">{eyebrow}</div>
        """

    badge_html = ""
    if badge:
        badge_html = f"""
        <span style="
            margin-left: 10px;
            padding: 5px 10px;
            border-radius: 20px;
            background: rgba(183,255,0,0.12);
            color: #B7FF00;
            font-size: 11px;
        ">{badge}</span>
        """

    subtitle_html = ""
    if subtitle:
        subtitle_html = f"""
        <p style="
            color: #A4AEA5;
            font-size: 15px;
            line-height: 1.6;
            margin: 8px 0 0 0;
        ">{subtitle}</p>
        """

    st.markdown(
        f"""
        <div style="
            width: 100%;
            text-align: {align};
            margin: 8px 0 26px 0;
            padding-bottom: 18px;
            border-bottom: 1px solid rgba(255,255,255,0.09);
        ">
            {eyebrow_html}
            <h1 style="
                color: #F4F7F2;
                font-family: 'Manrope', sans-serif;
                font-size: 30px;
                font-weight: 800;
                margin: 0;
            ">{icon} {title}{badge_html}</h1>
            {subtitle_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
