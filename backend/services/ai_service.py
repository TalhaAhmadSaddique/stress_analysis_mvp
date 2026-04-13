"""Call Anthropic Claude or Ollama for stress analysis JSON."""

from __future__ import annotations

import os
from typing import Any

import httpx
from anthropic import Anthropic

ANALYSIS_PROMPT_TEMPLATE = """Return ONLY valid JSON. No extra text.

{{
  "emotion": "string",
  "stress_level": "low | medium | high",
  "explanation": "max 20 words",
  "recommendations": [
    "string",
    "string",
    "string"
  ]
}}

Task:
Analyze the user's emotional state and stress level based on their input.
Generate 1–3 short, actionable recommendations focused on burnout prevention and stress management.

Rules:
- Keep tone empathetic and supportive
- Avoid medical or clinical claims
- Recommendations must be practical and simple
- Gen-Z friendly tone
- stress_level must be exactly one of: low, medium, high (lowercase)
- explanation must be 20 words or fewer (count before answering)
- recommendations: include between 1 and 3 strings only

User input:
{user_input}
"""


class AIServiceError(Exception):
    """Raised when the AI provider call fails or returns unusable data."""


def _build_prompt(user_input: str) -> str:
    return ANALYSIS_PROMPT_TEMPLATE.format(user_input=user_input)


async def get_raw_analysis(user_input: str) -> str:
    """
    Call the configured AI provider and return the raw text response (expected JSON).
    Raises AIServiceError on HTTP errors, API errors, or empty response.
    """
    use_ollama = os.getenv("USE_OLLAMA", "false").lower() in ("1", "true", "yes")
    if use_ollama:
        return await _ollama_generate(user_input)
    return await _claude_generate(user_input)


async def _ollama_generate(user_input: str) -> str:
    base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "llama3.2:latest")
    url = f"{base}/api/generate"
    payload: dict[str, Any] = {
        "model": model,
        "prompt": _build_prompt(user_input),
        "stream": False,
    }
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            r = await client.post(url, json=payload)
            r.raise_for_status()
            body = r.json()
    except httpx.HTTPError as e:
        raise AIServiceError(str(e)) from e
    except ValueError as e:
        raise AIServiceError("Invalid Ollama response") from e

    text = body.get("response")
    if not text or not isinstance(text, str):
        raise AIServiceError("Empty Ollama response")
    return text


async def _claude_generate(user_input: str) -> str:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise AIServiceError("ANTHROPIC_API_KEY is not set")

    model = "claude-3-haiku-20240307"
    prompt = _build_prompt(user_input)

    try:
        client = Anthropic(api_key=api_key)
        # Run sync client in thread pool would block; use sync in async with to_thread
        import asyncio

        def _call() -> str:
            msg = client.messages.create(
                model=model,
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
            blocks = msg.content
            if not blocks:
                return ""
            parts: list[str] = []
            for block in blocks:
                if hasattr(block, "text"):
                    parts.append(block.text)
            return "".join(parts).strip()

        text = await asyncio.to_thread(_call)
    except Exception as e:
        raise AIServiceError(str(e)) from e

    if not text:
        raise AIServiceError("Empty Claude response")
    return text
