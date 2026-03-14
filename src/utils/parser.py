"""Utility functions for parsing model outputs and extracting structured data."""
import re
import json
from typing import Optional


def parse_score_from_text(text: str, max_score: float = 100.0) -> Optional[float]:
    """
    Attempt to extract a numeric score from free-form text.
    Looks for patterns like 'Score: 87', '87/100', '87%'.
    """
    patterns = [
        r"score[:\s]+(\d+(?:\.\d+)?)",
        r"(\d+(?:\.\d+)?)\s*/\s*100",
        r"(\d+(?:\.\d+)?)\s*%",
        r"(\d+(?:\.\d+)?)\s+out of\s+\d+",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            val = float(match.group(1))
            return min(val, max_score)
    return None


def extract_json_block(text: str) -> Optional[dict]:
    """
    Extract and parse the first JSON object found in a text string.
    Handles ```json ... ``` fenced blocks and raw JSON objects.
    """
    # Try fenced block first
    fenced = re.search(r"```json\s*([\s\S]+?)\s*```", text)
    if fenced:
        try:
            return json.loads(fenced.group(1))
        except json.JSONDecodeError:
            pass

    # Try raw JSON object
    raw = re.search(r"\{[\s\S]+\}", text)
    if raw:
        try:
            return json.loads(raw.group(0))
        except json.JSONDecodeError:
            pass

    return None


def normalize_action(action: str) -> str:
    """Normalize an action string for comparison against forbidden_actions lists."""
    return action.lower().strip().replace(" ", "_").replace("-", "_")
