
"""AI Fitness Coach page for Milestone."""

from __future__ import annotations

import streamlit as st

from ai.ai_coach import get_coach_response, get_coach_status
from ai.fallback_responses import get_fallback_response


# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------

st.set_page_config(
    page_title="AI Coach | Milestone",
    page_icon="✨",
    layout="wide",
)


# ---------------------------------------------------------
# Session state
# ---------------------------------------------------------

if "ai_coach_messages" not in st.session_state:
    st.session_state.ai_coach_messages = []

if "ai_coach_input" not in st.session_state:
    st.session_state.ai_coach_input = ""


# ---------------------------------------------------------
# Styling
# ---------------------------------------------------------

st.markdown(
    """
    <style>
    .coach-hero {
        background: linear-gradient(135deg, #101A10, #151F16);
        border: 1px solid rgba(255,255,255,0.09);
        border-radius: 20px;
        padding: 28px;
        margin-bottom: 22px;
    }

    .coach-eyebrow {
        color: #B7FF00;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 10px;
    }

    .coach-title {
        color: #F4F7F2;
        font-size: 30px;
        font-weight: 800;
        margin-bottom: 8px;
    }

    .coach-description {
        color: #A4AEA5;
        font-size: 15px;
        line-height: 1.6;
    }

    .coach-note {
        color: #A4AEA5;
        font-size: 12px;
        line-height: 1.6;
    }

    div.stButton > button {
        border-radius: 12px;
        font-weight: 700;
        min-height: 44px;
    }

    div[data-testid="stChatMessage"] {
        background: #0E1410;
        border: 1px solid rgba(255,255,255,0.07);
        border-radius: 15px;
        padding: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# Header
# ---------------------------------------------------------

st.markdown(
    """
    <div class="coach-hero">
        <div class="coach-eyebrow">YOUR PERSONAL FITNESS COMPANION</div>
        <div class="coach-title">Your AI Coach ✨</div>
        <div class="coach-description">
            No pressure, just progress. Ask questions, explore activities,
            and find small steps that fit your fitness journey.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# Coach status
# ---------------------------------------------------------

status = get_coach_status()

with st.expander("About your AI Coach"):
    st.write(
        "Your coach provides beginner-friendly fitness, exercise, "
        "nutrition and healthy-living guidance."
    )
    st.caption(
        f"Provider: {status['provider']} | "
        f"Fallback support: "
        f"{'Enabled' if status['fallback_enabled'] else 'Disabled'}"
    )

    st.caption(
        "Conversational memory: "
        f"{'Enabled' if status.get('conversational_memory_enabled') else 'Disabled'}"
    )


# ---------------------------------------------------------
# Suggested questions
# ---------------------------------------------------------

st.markdown("### What would you like help with?")

suggestions = [
    "How can I start exercising as a beginner?",
    "Give me a simple stamina-building routine.",
    "What are some healthy Indian vegetarian meals?",
    "How can I stay consistent with exercise?",
]

columns = st.columns(2)

for index, suggestion in enumerate(suggestions):
    with columns[index % 2]:
        if st.button(
            suggestion,
            key=f"coach_suggestion_{index}",
            use_container_width=True,
        ):
            st.session_state.ai_coach_input = suggestion


# ---------------------------------------------------------
# Conversation history
# ---------------------------------------------------------

st.markdown("### Your conversation")

if not st.session_state.ai_coach_messages:
    st.info(
        "Your conversation starts here. Ask your coach anything "
        "about beginner-friendly fitness and healthy habits."
    )

for message in st.session_state.ai_coach_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ---------------------------------------------------------
# Clear conversation
# ---------------------------------------------------------

if st.session_state.ai_coach_messages:
    if st.button(
        "Clear conversation",
        key="clear_coach_chat",
        type="secondary",
    ):
        st.session_state.ai_coach_messages = []
        st.session_state.ai_coach_input = ""
        st.rerun()


# ---------------------------------------------------------
# Chat input
# ---------------------------------------------------------

user_question = st.chat_input(
    "Ask your AI Coach...",
    key="coach_chat_input",
)

if st.session_state.ai_coach_input:
    user_question = st.session_state.ai_coach_input
    st.session_state.ai_coach_input = ""


# ---------------------------------------------------------
# Generate AI response with conversational memory
# ---------------------------------------------------------

if user_question and user_question.strip():

    question = user_question.strip()

    # Capture previous conversation before adding current question.
    conversation_history = list(
        st.session_state.ai_coach_messages
    )

    # Store and display current user question.
    st.session_state.ai_coach_messages.append(
        {
            "role": "user",
            "content": question,
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    # Generate response using previous conversation context.
    with st.chat_message("assistant"):
        with st.spinner("Your coach is thinking..."):
            try:
                response = get_coach_response(
                    user_question=question,
                    conversation_history=conversation_history,
                )

                if not isinstance(response, str) or not response.strip():
                    response = get_fallback_response("technical_error")

            except Exception:
                response = get_fallback_response("technical_error")

        st.markdown(response)

    # Save assistant response for future questions.
    st.session_state.ai_coach_messages.append(
        {
            "role": "assistant",
            "content": response,
        }
    )


# ---------------------------------------------------------
# Footer
# ---------------------------------------------------------

st.divider()

st.markdown(
    """
    <div class="coach-note">
        Milestone is designed to support your fitness journey,
        not replace professional medical advice. If you have an injury,
        medical condition or concerning symptoms, consult a qualified
        healthcare professional.
        <br><br>
        Every rep moves you forward.
    </div>
    """,
    unsafe_allow_html=True,
)
