
"""Reusable confirmation dialog component for the Milestone Streamlit app.

The component asks for explicit confirmation before a caller performs an
operation. It never performs deletion, account changes, or database updates.
"""

from __future__ import annotations

from html import escape
from typing import Literal


ButtonType = Literal["primary", "secondary"]


def _validate_text(
    value: str,
    field_name: str,
    *,
    allow_empty: bool = False,
) -> None:
    """Validate text used by the dialog."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string")

    if not allow_empty and not value.strip():
        raise ValueError(f"{field_name} cannot be empty")


def build_confirmation_message_html(
    *,
    message: str,
    warning: str | None = None,
) -> str:
    """Build safely escaped explanatory markup for the dialog body."""
    _validate_text(message, "message")

    if warning is not None:
        _validate_text(warning, "warning", allow_empty=True)

    warning_html = ""

    if warning and warning.strip():
        warning_html = (
            '<div class="ms-global-callout" data-variant="warning">'
            f"{escape(warning)}"
            "</div>"
        )

    return (
        '<div class="ms-confirmation-message">'
        f"<p>{escape(message)}</p>"
        f"{warning_html}"
        "</div>"
    )


def render_confirmation_dialog(
    *,
    title: str,
    message: str,
    key: str,
    trigger_label: str = "Continue",
    confirm_label: str = "Confirm",
    cancel_label: str = "Cancel",
    warning: str | None = None,
    confirm_button_type: ButtonType = "primary",
    trigger_button_type: ButtonType = "secondary",
) -> bool:
    """Render a trigger button and confirmation modal.

    Returns True only on the run in which the user presses Confirm.
    The caller is responsible for performing the requested operation.

    Requires Streamlit 1.33 or newer for st.dialog support.
    """
    for value, field_name in (
        (title, "title"),
        (message, "message"),
        (key, "key"),
        (trigger_label, "trigger_label"),
        (confirm_label, "confirm_label"),
        (cancel_label, "cancel_label"),
    ):
        _validate_text(value, field_name)

    if warning is not None:
        _validate_text(warning, "warning", allow_empty=True)

    if confirm_button_type not in ("primary", "secondary"):
        raise ValueError(
            "confirm_button_type must be 'primary' or 'secondary'"
        )

    if trigger_button_type not in ("primary", "secondary"):
        raise ValueError(
            "trigger_button_type must be 'primary' or 'secondary'"
        )

    try:
        import streamlit as st
    except ImportError as exc:
        raise RuntimeError(
            "Streamlit is required to render a confirmation dialog. "
            "Install project dependencies with: "
            "pip install -r requirements.txt"
        ) from exc

    open_state_key = f"milestone_dialog_{key}_open"
    trigger_key = f"milestone_dialog_{key}_trigger"
    confirm_key = f"milestone_dialog_{key}_confirm"
    cancel_key = f"milestone_dialog_{key}_cancel"

    if open_state_key not in st.session_state:
        st.session_state[open_state_key] = False

    if st.button(
        trigger_label,
        key=trigger_key,
        type=trigger_button_type,
    ):
        st.session_state[open_state_key] = True

    confirmed = False

    if st.session_state[open_state_key]:
        body_html = build_confirmation_message_html(
            message=message,
            warning=warning,
        )

        @st.dialog(title)
        def _show_dialog() -> None:
            nonlocal confirmed

            st.markdown(body_html, unsafe_allow_html=True)

            confirm_column, cancel_column = st.columns(2)

            with confirm_column:
                if st.button(
                    confirm_label,
                    key=confirm_key,
                    type=confirm_button_type,
                    use_container_width=True,
                ):
                    confirmed = True
                    st.session_state[open_state_key] = False

            with cancel_column:
                if st.button(
                    cancel_label,
                    key=cancel_key,
                    type="secondary",
                    use_container_width=True,
                ):
                    st.session_state[open_state_key] = False

        _show_dialog()

    return confirmed


__all__ = [
    "build_confirmation_message_html",
    "render_confirmation_dialog",
]
