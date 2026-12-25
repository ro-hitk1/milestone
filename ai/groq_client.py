
"""
Groq API client for Milestone's AI Fitness Coach Assistant.

API keys are loaded from:
1. The GROQ_API_KEY environment variable.
2. The project's .env file.
3. Streamlit secrets (when available).

Never hardcode API keys in this file.
"""

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional

from dotenv import load_dotenv


# Load .env from the project root.
# Existing environment variables take precedence.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=False)


DEFAULT_MODEL = "llama-3.3-70b-versatile"
DEFAULT_BASE_URL = (
    "https://api.groq.com/openai/v1/chat/completions"
)

USER_AGENT = "MilestoneFitnessCoach/1.0"


class GroqClientError(Exception):
    """Base exception for Groq client errors."""


class GroqConfigurationError(GroqClientError):
    """Raised when Groq configuration is missing or invalid."""


class GroqAPIError(GroqClientError):
    """Raised when the Groq API returns an error."""


class GroqRateLimitError(GroqAPIError):
    """Raised when the API rate limit is reached."""


def _load_api_key() -> str:
    """Load the API key without exposing it in errors or logs."""

    api_key = os.getenv("GROQ_API_KEY", "").strip()

    if api_key:
        return api_key

    try:
        import streamlit as st

        api_key = str(
            st.secrets.get("GROQ_API_KEY", "")
        ).strip()

        if api_key:
            return api_key

    except Exception:
        # Streamlit secrets may not exist outside the app.
        pass

    raise GroqConfigurationError(
        "Groq API key is missing. Configure GROQ_API_KEY "
        "in your environment, .env file, or Streamlit secrets."
    )


class GroqClient:
    """Small, dependency-light client for Groq chat completions."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: int = 30,
    ) -> None:

        self.api_key = (api_key or _load_api_key()).strip()

        self.model = (
            model or os.getenv("GROQ_MODEL", DEFAULT_MODEL)
        ).strip()

        self.base_url = (
            base_url
            or os.getenv("GROQ_BASE_URL", DEFAULT_BASE_URL)
        ).strip()

        self.timeout = timeout

        if not self.api_key:
            raise GroqConfigurationError(
                "Groq API key cannot be empty."
            )

        if not self.model:
            raise GroqConfigurationError(
                "Groq model cannot be empty."
            )

        if not self.base_url.startswith("https://"):
            raise GroqConfigurationError(
                "Groq API URL must use HTTPS."
            )

        if not isinstance(timeout, int) or timeout <= 0:
            raise GroqConfigurationError(
                "Timeout must be a positive integer."
            )

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.4,
        max_tokens: int = 700,
        top_p: float = 1.0,
    ) -> str:
        """
        Send a conversation to Groq and return its response.

        Each message must contain:
            role: system, user, or assistant
            content: non-empty string
        """

        if not isinstance(messages, list) or not messages:
            raise ValueError(
                "Messages must be a non-empty list."
            )

        for message in messages:

            if not isinstance(message, dict):
                raise ValueError(
                    "Each message must be a dictionary."
                )

            if message.get("role") not in {
                "system",
                "user",
                "assistant",
            }:
                raise ValueError("Invalid message role.")

            if not isinstance(message.get("content"), str):
                raise ValueError(
                    "Message content must be text."
                )

            if not message["content"].strip():
                raise ValueError(
                    "Message content cannot be empty."
                )

        if not isinstance(temperature, (int, float)):
            raise ValueError("Temperature must be numeric.")

        if not 0 <= temperature <= 2:
            raise ValueError(
                "Temperature must be between 0 and 2."
            )

        if not isinstance(max_tokens, int) or max_tokens <= 0:
            raise ValueError(
                "max_tokens must be a positive integer."
            )

        if not isinstance(top_p, (int, float)) or not 0 < top_p <= 1:
            raise ValueError(
                "top_p must be greater than 0 and at most 1."
            )

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "top_p": top_p,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        }

        request = urllib.request.Request(
            self.base_url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.timeout,
            ) as response:

                response_data = json.loads(
                    response.read().decode("utf-8")
                )

        except urllib.error.HTTPError as error:

            status_code = error.code

            if status_code == 429:
                raise GroqRateLimitError(
                    "Groq rate limit reached. Please try again later."
                ) from None

            if status_code == 401:
                raise GroqAPIError(
                    "Groq rejected the API key. Check your credentials."
                ) from None

            if status_code == 403:
                raise GroqAPIError(
                    "Groq returned HTTP 403. Access may be blocked "
                    "by Cloudflare or another security restriction."
                ) from None

            try:
                error_body = error.read().decode("utf-8")
                error_data = json.loads(error_body)

                api_error = error_data.get("error", {})
                message = (
                    api_error.get("message")
                    if isinstance(api_error, dict)
                    else None
                )

            except Exception:
                message = None

            if not message:
                message = "The Groq API rejected the request."

            raise GroqAPIError(
                f"Groq API error ({status_code}): {message}"
            ) from None

        except urllib.error.URLError:
            raise GroqAPIError(
                "Could not connect to Groq. "
                "Check your internet connection."
            ) from None

        except (TimeoutError, OSError):
            raise GroqAPIError(
                "The Groq request timed out or the connection failed."
            ) from None

        except json.JSONDecodeError:
            raise GroqAPIError(
                "Groq returned an invalid JSON response."
            ) from None

        try:
            content = (
                response_data["choices"][0]["message"]["content"]
            )

        except (KeyError, IndexError, TypeError):
            raise GroqAPIError(
                "Groq returned an unexpected response format."
            ) from None

        if not isinstance(content, str) or not content.strip():
            raise GroqAPIError(
                "Groq returned an empty assistant response."
            )

        return content.strip()

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.4,
        max_tokens: int = 700,
    ) -> str:
        """Generate a response using a system prompt and user question."""

        if not isinstance(system_prompt, str) or not system_prompt.strip():
            raise ValueError(
                "System prompt cannot be empty."
            )

        if not isinstance(user_prompt, str) or not user_prompt.strip():
            raise ValueError(
                "User prompt cannot be empty."
            )

        return self.chat(
            messages=[
                {
                    "role": "system",
                    "content": system_prompt.strip(),
                },
                {
                    "role": "user",
                    "content": user_prompt.strip(),
                },
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )


def get_groq_client() -> GroqClient:
    """Create a Groq client when the application needs one."""

    return GroqClient()
