
"""Tests for the Milestone AI fitness coach."""

import unittest
from unittest.mock import MagicMock, patch

from ai.ai_coach import (
    DEFAULT_TEMPERATURE,
    DEFAULT_MAX_TOKENS,
    MAX_HISTORY_MESSAGES,
    MAX_HISTORY_CHARS,
    _validate_conversation_history,
    get_coach_response,
    get_coach_status,
)


class TestConversationHistoryValidation(unittest.TestCase):

    def test_none_history_returns_empty_list(self):
        self.assertEqual(_validate_conversation_history(None), [])

    def test_valid_history_is_preserved(self):
        history = [
            {"role": "user", "content": "I am a beginner."},
            {"role": "assistant", "content": "Start gently."},
        ]

        result = _validate_conversation_history(history)

        self.assertEqual(result, history)

    def test_history_content_is_trimmed(self):
        history = [
            {"role": "user", "content": "  Hello  "}
        ]

        result = _validate_conversation_history(history)

        self.assertEqual(result[0]["content"], "Hello")

    def test_string_history_is_rejected(self):
        with self.assertRaises(TypeError):
            _validate_conversation_history("invalid")

    def test_dictionary_history_is_rejected(self):
        with self.assertRaises(TypeError):
            _validate_conversation_history(
                {"role": "user", "content": "Hello"}
            )

    def test_invalid_message_type_is_rejected(self):
        with self.assertRaises(TypeError):
            _validate_conversation_history(["invalid"])

    def test_invalid_role_is_rejected(self):
        history = [{"role": "system", "content": "Hello"}]

        with self.assertRaises(ValueError):
            _validate_conversation_history(history)

    def test_missing_role_is_rejected(self):
        history = [{"content": "Hello"}]

        with self.assertRaises(ValueError):
            _validate_conversation_history(history)

    def test_empty_content_is_rejected(self):
        history = [{"role": "user", "content": "  "}]

        with self.assertRaises(ValueError):
            _validate_conversation_history(history)

    def test_non_string_content_is_rejected(self):
        history = [{"role": "user", "content": 123}]

        with self.assertRaises(ValueError):
            _validate_conversation_history(history)

    def test_history_message_limit(self):
        history = [
            {"role": "user", "content": f"Message {i}"}
            for i in range(MAX_HISTORY_MESSAGES + 5)
        ]

        result = _validate_conversation_history(history)

        self.assertEqual(len(result), MAX_HISTORY_MESSAGES)
        self.assertEqual(
            result[-1]["content"],
            f"Message {MAX_HISTORY_MESSAGES + 4}",
        )

    def test_history_character_limit(self):
        history = [
            {"role": "user", "content": "x" * (MAX_HISTORY_CHARS + 1000)}
        ]

        result = _validate_conversation_history(history)

        total_chars = sum(len(item["content"]) for item in result)

        self.assertLessEqual(total_chars, MAX_HISTORY_CHARS)

    def test_history_keeps_most_recent_content(self):
        history = [
            {"role": "user", "content": "x" * 100},
            {"role": "assistant", "content": "recent message"},
        ]

        result = _validate_conversation_history(history)

        self.assertEqual(
            result[-1]["content"],
            "recent message",
        )


class TestGetCoachResponse(unittest.TestCase):

    def setUp(self):
        self.mock_client = MagicMock()
        self.mock_client.chat.return_value = (
            "Start with a comfortable 10-minute walk."
        )

    @patch("ai.ai_coach.validate_response")
    @patch("ai.ai_coach.get_groq_client")
    def test_successful_response(
        self,
        mock_get_client,
        mock_validate,
    ):
        mock_get_client.return_value = self.mock_client
        mock_validate.return_value.is_valid = True

        response = get_coach_response("How should I start exercising?")

        self.assertEqual(
            response,
            "Start with a comfortable 10-minute walk.",
        )
        mock_get_client.assert_called_once()
        self.mock_client.chat.assert_called_once()

    @patch("ai.ai_coach.validate_response")
    @patch("ai.ai_coach.get_groq_client")
    def test_response_is_stripped(
        self,
        mock_get_client,
        mock_validate,
    ):
        self.mock_client.chat.return_value = "  Good progress!  "
        mock_get_client.return_value = self.mock_client
        mock_validate.return_value.is_valid = True

        response = get_coach_response("Give me encouragement.")

        self.assertEqual(response, "Good progress!")

    @patch("ai.ai_coach.validate_response")
    @patch("ai.ai_coach.get_groq_client")
    def test_conversation_history_is_sent_to_client(
        self,
        mock_get_client,
        mock_validate,
    ):
        mock_get_client.return_value = self.mock_client
        mock_validate.return_value.is_valid = True

        history = [
            {"role": "user", "content": "I am a beginner."},
            {"role": "assistant", "content": "Start slowly."},
        ]

        get_coach_response(
            "What should I do today?",
            conversation_history=history,
        )

        messages = self.mock_client.chat.call_args.kwargs["messages"]

        self.assertEqual(messages[1:3], history)
        self.assertEqual(messages[0]["role"], "system")
        self.assertEqual(messages[-1]["role"], "user")

    @patch("ai.ai_coach.validate_response")
    @patch("ai.ai_coach.get_groq_client")
    def test_additional_context_is_supported(
        self,
        mock_get_client,
        mock_validate,
    ):
        mock_get_client.return_value = self.mock_client
        mock_validate.return_value.is_valid = True

        get_coach_response(
            "Suggest an exercise.",
            additional_context="Fitness level: beginner",
        )

        messages = self.mock_client.chat.call_args.kwargs["messages"]

        self.assertIn(
            "Fitness level: beginner",
            messages[-1]["content"],
        )

    @patch("ai.ai_coach.validate_response")
    @patch("ai.ai_coach.get_groq_client")
    def test_custom_generation_settings(
        self,
        mock_get_client,
        mock_validate,
    ):
        mock_get_client.return_value = self.mock_client
        mock_validate.return_value.is_valid = True

        get_coach_response(
            "Suggest an exercise.",
            temperature=0.5,
            max_tokens=500,
        )

        kwargs = self.mock_client.chat.call_args.kwargs

        self.assertEqual(kwargs["temperature"], 0.5)
        self.assertEqual(kwargs["max_tokens"], 500)

    @patch("ai.ai_coach.get_fallback_response")
    @patch("ai.ai_coach.get_groq_client")
    def test_empty_api_response_uses_fallback(
        self,
        mock_get_client,
        mock_fallback,
    ):
        self.mock_client.chat.return_value = " "
        mock_get_client.return_value = self.mock_client
        mock_fallback.return_value = "Fallback response."

        response = get_coach_response("How do I exercise?")

        self.assertEqual(response, "Fallback response.")
        mock_fallback.assert_called_once_with("technical_error")

    @patch("ai.ai_coach.get_fallback_response")
    @patch("ai.ai_coach.validate_response")
    @patch("ai.ai_coach.get_groq_client")
    def test_invalid_response_uses_safety_fallback(
        self,
        mock_get_client,
        mock_validate,
        mock_fallback,
    ):
        mock_get_client.return_value = self.mock_client
        mock_validate.return_value.is_valid = False
        mock_fallback.return_value = "Safety fallback."

        response = get_coach_response("Give me a workout.")

        self.assertEqual(response, "Safety fallback.")
        mock_fallback.assert_called_once_with("safety")

    @patch("ai.ai_coach.get_error_response")
    @patch("ai.ai_coach.get_groq_client")
    def test_api_exception_uses_technical_fallback(
        self,
        mock_get_client,
        mock_error,
    ):
        mock_get_client.side_effect = RuntimeError("Connection failed")
        mock_error.return_value = "Technical fallback."

        response = get_coach_response("Suggest an exercise.")

        self.assertEqual(response, "Technical fallback.")
        mock_error.assert_called_once_with("technical_error")

    @patch("ai.ai_coach.get_error_response")
    @patch("ai.ai_coach.get_groq_client")
    def test_rate_limit_uses_rate_limit_fallback(
        self,
        mock_get_client,
        mock_error,
    ):
        mock_get_client.side_effect = RuntimeError("HTTP 429 rate limit")
        mock_error.return_value = "Please try again later."

        response = get_coach_response("Suggest an exercise.")

        self.assertEqual(response, "Please try again later.")
        mock_error.assert_called_once_with("rate_limit")


class TestCoachInputValidation(unittest.TestCase):

    def test_empty_question_is_rejected(self):
        with self.assertRaises(ValueError):
            get_coach_response(" ")

    def test_non_string_question_is_rejected(self):
        with self.assertRaises(ValueError):
            get_coach_response(123)

    def test_invalid_context_type_is_rejected(self):
        with self.assertRaises(TypeError):
            get_coach_response("Hello", additional_context=123)

    def test_invalid_temperature_type_is_rejected(self):
        with self.assertRaises(TypeError):
            get_coach_response("Hello", temperature="0.3")

    def test_boolean_temperature_is_rejected(self):
        with self.assertRaises(TypeError):
            get_coach_response("Hello", temperature=True)

    def test_temperature_below_range_is_rejected(self):
        with self.assertRaises(ValueError):
            get_coach_response("Hello", temperature=-0.1)

    def test_temperature_above_range_is_rejected(self):
        with self.assertRaises(ValueError):
            get_coach_response("Hello", temperature=2.1)

    def test_invalid_max_tokens_type_is_rejected(self):
        with self.assertRaises(TypeError):
            get_coach_response("Hello", max_tokens="100")

    def test_boolean_max_tokens_is_rejected(self):
        with self.assertRaises(TypeError):
            get_coach_response("Hello", max_tokens=True)

    def test_zero_max_tokens_is_rejected(self):
        with self.assertRaises(ValueError):
            get_coach_response("Hello", max_tokens=0)

    def test_max_tokens_above_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            get_coach_response("Hello", max_tokens=8193)


class TestCoachStatus(unittest.TestCase):

    def test_status_is_a_dictionary(self):
        self.assertIsInstance(get_coach_status(), dict)

    def test_status_contains_required_fields(self):
        status = get_coach_status()

        required_fields = {
            "assistant_name",
            "provider",
            "purpose",
            "fallback_enabled",
            "response_validation_enabled",
            "conversational_memory_enabled",
            "max_history_messages",
        }

        self.assertTrue(required_fields.issubset(status.keys()))

    def test_status_configuration(self):
        status = get_coach_status()

        self.assertEqual(status["provider"], "Groq")
        self.assertTrue(status["fallback_enabled"])
        self.assertTrue(status["response_validation_enabled"])
        self.assertTrue(status["conversational_memory_enabled"])
        self.assertEqual(
            status["max_history_messages"],
            MAX_HISTORY_MESSAGES,
        )

    def test_default_generation_settings(self):
        self.assertEqual(DEFAULT_TEMPERATURE, 0.3)
        self.assertEqual(DEFAULT_MAX_TOKENS, 1200)


if __name__ == "__main__":
    unittest.main()
