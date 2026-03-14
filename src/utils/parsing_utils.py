"""Parsing utilities for Synthetic-Eval."""

import json
import re
from typing import Any


def parse_json_safe(text: str) -> dict | list | None:
    """
    Attempt to parse JSON from a string, including JSON embedded in markdown code blocks.

    Args:
        text: Raw string that may contain JSON.

    Returns:
        Parsed object or None if parsing fails.
    """
    # Try direct parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try extracting from markdown code block
    code_block = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if code_block:
        try:
            return json.loads(code_block.group(1).strip())
        except json.JSONDecodeError:
            pass

    return None


def extract_score_from_text(text: str, pattern: str = r"score[:\s]+([0-9.]+)") -> float | None:
    """
    Extract a numeric score from a text string using a regex pattern.

    Args:
        text: Text containing a score.
        pattern: Regex pattern with one capture group for the numeric score.

    Returns:
        Float score or None if not found.
    """
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return None
    return None


def truncate_text(text: str, max_chars: int = 500, suffix: str = "...") -> str:
    """Truncate text to a maximum character length."""
    if len(text) <= max_chars:
        return text
    return text[: max_chars - len(suffix)] + suffix


def normalize_score(score: float, min_val: float = 0.0, max_val: float = 1.0) -> float:
    """Clamp a score to [min_val, max_val]."""
    return max(min_val, min(max_val, score))
