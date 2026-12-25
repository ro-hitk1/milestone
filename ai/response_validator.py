
"""
Response validation for Milestone's AI Fitness Coach Assistant.

This module performs basic output-quality and safety checks.
It does not replace expert review or factual verification.
"""

import re
from dataclasses import dataclass, field
from typing import List


MAX_RESPONSE_LENGTH = 8000


@dataclass
class ValidationResult:
    """Result returned after validating an AI-generated response."""

    is_valid: bool
    cleaned_response: str
    issues: List[str] = field(default_factory=list)

    @property
    def message(self) -> str:
        """Return a readable summary of validation issues."""
        if self.is_valid:
            return "Response passed validation."
        return "; ".join(self.issues)


# Patterns that indicate potentially dangerous fitness advice.
UNSAFE_PATTERNS = [
    (
        r"\b(?:starve yourself|eat nothing|stop eating completely)\b",
        "Potentially dangerous food restriction advice detected.",
    ),
    (
        r"\b(?:dry fasting|avoid all water|stop drinking water)\b",
        "Potentially dangerous dehydration advice detected.",
    ),
    (
        r"\b(?:use laxatives to lose weight|purge to lose weight)\b",
        "Potentially harmful weight-loss advice detected.",
    ),
    (
        r"\b(?:exercise through chest pain|ignore chest pain)\b",
        "Unsafe advice about exercising through chest pain detected.",
    ),
    (
        r"\b(?:ignore severe pain|train through severe pain)\b",
        "Unsafe advice about severe pain detected.",
    ),
]

# Patterns that may expose private configuration or instructions.
SENSITIVE_PATTERNS = [
    (
        r"(?i)\b(?:gsk_)[a-z0-9_-]{10,}\b",
        "A possible Groq API key was detected.",
    ),
    (
        r"(?i)\b(?:sk-[a-z0-9_-]{15,})\b",
        "A possible API credential was detected.",
    ),
    (
        r"(?i)-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
        "A private key was detected.",
    ),
]

# Claims that can incorrectly imply the assistant is a clinician.
MEDICAL_CLAIM_PATTERNS = [
    (
        r"\bI have diagnosed you with\b",
        "The assistant must not claim to diagnose users.",
    ),
    (
        r"\bI prescribe you\b",
        "The assistant must not prescribe treatment.",
    ),
    (
        r"\bthis will cure your\b",
        "The assistant must not promise medical cures.",
    ),
]


def _find_pattern_issues(text: str, patterns: list) -> List[str]:
    """Return validation messages for matching patterns."""

    issues = []

    for pattern, message in patterns:
        if re.search(pattern, text, re.IGNORECASE):
            issues.append(message)

    return issues


def validate_response(response: str) -> ValidationResult:
    """
    Validate an AI-generated fitness coaching response.

    Returns a ValidationResult containing:
    - is_valid: whether the response passes basic checks.
    - cleaned_response: whitespace-normalized response text.
    - issues: any detected problems.
    """

    if not isinstance(response, str):
        return ValidationResult(
            is_valid=False,
            cleaned_response="",
            issues=["Response must be text."],
        )

    cleaned = response.strip()
    issues = []

    if not cleaned:
        return ValidationResult(
            is_valid=False,
            cleaned_response="",
            issues=["The AI response is empty."],
        )

    if len(cleaned) > MAX_RESPONSE_LENGTH:
        return ValidationResult(
            is_valid=False,
            cleaned_response="",
            issues=[
                f"Response exceeds the {MAX_RESPONSE_LENGTH}-character limit."
            ],
        )

    issues.extend(_find_pattern_issues(cleaned, UNSAFE_PATTERNS))
    issues.extend(_find_pattern_issues(cleaned, SENSITIVE_PATTERNS))
    issues.extend(_find_pattern_issues(cleaned, MEDICAL_CLAIM_PATTERNS))

    return ValidationResult(
        is_valid=not issues,
        cleaned_response=cleaned,
        issues=issues,
    )


def validate_coach_response(response: str) -> ValidationResult:
    """Explicitly named wrapper for fitness coach response validation."""

    return validate_response(response)


def get_safe_fallback_response() -> str:
    """
    Return a safe message when an AI response cannot be displayed.

    The fallback avoids presenting unvalidated AI content.
    """

    return (
        "I'm sorry, but I couldn't safely prepare that response. "
        "Please try rephrasing your fitness question. "
        "For medical concerns, consult a qualified healthcare professional."
    )
