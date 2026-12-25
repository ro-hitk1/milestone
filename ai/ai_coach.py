
"""Main AI fitness coach orchestration module for Milestone."""

from typing import Optional, Sequence

from ai.groq_client import get_groq_client
from ai.prompt_templates import get_system_prompt, build_fitness_prompt
from ai.response_validator import validate_response
from ai.fallback_responses import get_fallback_response, get_error_response


DEFAULT_TEMPERATURE = 0.3
DEFAULT_MAX_TOKENS = 1200

# Keep recent conversation context within reasonable token limits.
MAX_HISTORY_MESSAGES = 12
MAX_HISTORY_CHARS = 12000


def _validate_conversation_history(
    conversation_history: Optional[Sequence[dict]],
) -> list[dict]:
    """Validate and prepare previous conversation messages."""

    if conversation_history is None:
        return []

    if isinstance(conversation_history, (str, bytes)):
        raise TypeError("Conversation history must be a sequence of messages.")

    if not isinstance(conversation_history, (list, tuple)):
        raise TypeError("Conversation history must be a list or tuple.")

    allowed_roles = {"user", "assistant"}
    cleaned_history = []

    for message in conversation_history:
        if not isinstance(message, dict):
            raise TypeError("Each conversation message must be a dictionary.")

        role = message.get("role")
        content = message.get("content")

        if role not in allowed_roles:
            raise ValueError(
                "Conversation message role must be 'user' or 'assistant'."
            )

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Conversation message content cannot be empty.")

        cleaned_history.append(
            {
                "role": role,
                "content": content.strip(),
            }
        )

    # Retain only the most recent messages.
    cleaned_history = cleaned_history[-MAX_HISTORY_MESSAGES:]

    # Apply an additional character limit to control prompt size.
    limited_history = []
    remaining_chars = MAX_HISTORY_CHARS

    for message in reversed(cleaned_history):
        content = message["content"]

        if remaining_chars <= 0:
            break

        if len(content) > remaining_chars:
            content = content[-remaining_chars:]

        limited_history.append(
            {
                "role": message["role"],
                "content": content,
            }
        )

        remaining_chars -= len(content)

    limited_history.reverse()

    return limited_history


def get_coach_response(
    user_question: str,
    additional_context: Optional[str] = None,
    temperature: float = DEFAULT_TEMPERATURE,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    conversation_history: Optional[Sequence[dict]] = None,
) -> str:
    """
    Generate a fitness-coach response using Groq.

    Previous user and assistant messages can be supplied through
    conversation_history so the coach can understand follow-up questions.

    If the API fails or the response fails validation,
    return a predefined fallback response.
    """

    if not isinstance(user_question, str) or not user_question.strip():
        raise ValueError("User question cannot be empty.")

    if additional_context is not None and not isinstance(additional_context, str):
        raise TypeError("Additional context must be a string or None.")

    if isinstance(temperature, bool) or not isinstance(temperature, (int, float)):
        raise TypeError("Temperature must be a number.")

    if not 0 <= temperature <= 2:
        raise ValueError("Temperature must be between 0 and 2.")

    if isinstance(max_tokens, bool) or not isinstance(max_tokens, int):
        raise TypeError("Maximum tokens must be an integer.")

    if not 1 <= max_tokens <= 8192:
        raise ValueError("Maximum tokens must be between 1 and 8192.")

    history = _validate_conversation_history(conversation_history)

    try:
        client = get_groq_client()

        messages = [
            {
                "role": "system",
                "content": get_system_prompt(),
            }
        ]

        # Add recent conversation context.
        messages.extend(history)

        # Add the current question separately.
        messages.append(
            {
                "role": "user",
                "content": build_fitness_prompt(
                    user_question,
                    additional_context,
                ),
            }
        )

        response = client.chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        if not isinstance(response, str) or not response.strip():
            return get_fallback_response("technical_error")

        validation = validate_response(response)

        if not validation.is_valid:
            return get_fallback_response("safety")

        return response.strip()

    except Exception as error:
        error_name = type(error).__name__.lower()
        error_message = str(error).lower()

        if (
            "rate" in error_name
            or "rate limit" in error_message
            or "429" in error_message
        ):
            return get_error_response("rate_limit")

        return get_error_response("technical_error")


def get_coach_status() -> dict:
    """Return basic information about the AI coach configuration."""

    return {
        "assistant_name": "AI Fitness Coach Assistant",
        "provider": "Groq",
        "purpose": "Fitness, exercise, nutrition and healthy-living guidance",
        "fallback_enabled": True,
        "response_validation_enabled": True,
        "conversational_memory_enabled": True,
        "max_history_messages": MAX_HISTORY_MESSAGES,
    }
