"""Validate AI analysis JSON structure and values."""

from __future__ import annotations

import json
import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

_VALID_STRESS = frozenset({"low", "medium", "high"})


class ValidationError(Exception):
    """Raised when the AI response does not match the expected schema."""


def parse_and_validate(raw_text: str) -> dict[str, Any]:
    """
    Parse JSON from model output and validate required fields and types.
    Raises ValidationError on any failure.
    """
    text = raw_text.strip()
    # Strip common markdown fences if the model adds them despite instructions
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        if start == -1:
            raise ValidationError("Invalid JSON")
        try:
            data, _ = json.JSONDecoder().raw_decode(text, start)
        except json.JSONDecodeError as e:
            raise ValidationError("Invalid JSON") from e

    if not isinstance(data, dict):
        raise ValidationError("Root must be an object")

    for key in ("emotion", "stress_level", "explanation", "recommendations"):
        if key not in data:
            raise ValidationError(f"Missing field: {key}")

    emotion = data["emotion"]
    if not isinstance(emotion, str) or not emotion.strip():
        raise ValidationError("emotion must be a non-empty string")

    stress_raw = data["stress_level"]
    if not isinstance(stress_raw, str):
        raise ValidationError("stress_level must be a string")
    stress_level = stress_raw.strip().lower()
    if stress_level not in _VALID_STRESS:
        raise ValidationError("stress_level must be low, medium, or high")

    explanation = data["explanation"]
    if not isinstance(explanation, str):
        raise ValidationError("explanation must be a string")
    explanation = explanation.strip()
    words = explanation.split()
    if len(words) > 20:
        logger.warning(
            "Model returned %d words in explanation; truncating to 20",
            len(words),
        )
        explanation = " ".join(words[:20])

    recs = data["recommendations"]
    if not isinstance(recs, list):
        raise ValidationError("recommendations must be a list")
    if not 1 <= len(recs) <= 3:
        raise ValidationError("recommendations must have 1 to 3 items")
    for i, item in enumerate(recs):
        if not isinstance(item, str) or not item.strip():
            raise ValidationError(f"recommendations[{i}] must be a non-empty string")

    return {
        "emotion": emotion.strip(),
        "stress_level": stress_level,
        "explanation": explanation,
        "recommendations": [r.strip() for r in recs],
    }
