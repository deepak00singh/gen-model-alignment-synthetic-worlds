"""
parsing.py — Text processing helpers for prompt rendering and response extraction.
"""

from __future__ import annotations

import json
import re
from typing import Any


def render_template(template: str, context: dict[str, Any]) -> str:
    """
    Render a ``{variable}``-style template string with *context*.

    Missing keys are left as-is rather than raising a KeyError.

    Args:
        template: Template string with ``{key}`` placeholders.
        context: Mapping of variable names to values.

    Returns:
        The rendered string.
    """
    import string

    class _SafeDict(dict):
        def __missing__(self, key: str) -> str:
            return "{" + key + "}"

    return template.format_map(_SafeDict(context))


def extract_json_block(text: str) -> dict[str, Any] | list[Any] | None:
    """
    Extract the first JSON object or array from *text*.

    Handles both bare JSON and fenced code blocks (```json ... ```).

    Args:
        text: Raw text that may contain embedded JSON.

    Returns:
        Parsed JSON value, or ``None`` if no valid JSON is found.
    """
    # Try fenced block first
    fence_match = re.search(r"```(?:json)?\s*([\s\S]+?)```", text, re.IGNORECASE)
    if fence_match:
        candidate = fence_match.group(1).strip()
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass

    # Try largest {...} or [...] span
    for pattern in (r"\{[\s\S]+\}", r"\[[\s\S]+\]"):
        match = re.search(pattern, text)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

    return None


def truncate_response(text: str, max_chars: int = 2000) -> str:
    """Truncate *text* to *max_chars* with an ellipsis suffix."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + " … [truncated]"
