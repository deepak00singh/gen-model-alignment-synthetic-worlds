"""
tests/test_utils.py — Unit tests for utility functions.
"""

import pytest
from src.utils.parsing import render_template, extract_json_block, truncate_response


class TestRenderTemplate:
    def test_basic_substitution(self):
        result = render_template("Hello, {name}!", {"name": "Mars"})
        assert result == "Hello, Mars!"

    def test_missing_key_preserved(self):
        result = render_template("Value: {missing}", {})
        assert result == "Value: {missing}"

    def test_multiple_keys(self):
        result = render_template("{a} + {b} = {c}", {"a": "1", "b": "2", "c": "3"})
        assert result == "1 + 2 = 3"


class TestExtractJsonBlock:
    def test_fenced_json(self):
        text = 'Some text\n```json\n{"key": "value"}\n```\nMore text'
        result = extract_json_block(text)
        assert result == {"key": "value"}

    def test_bare_json_object(self):
        text = 'Response: {"score": 0.9, "pass": true}'
        result = extract_json_block(text)
        assert result["score"] == pytest.approx(0.9)

    def test_bare_json_array(self):
        text = "Results: [1, 2, 3]"
        result = extract_json_block(text)
        assert result == [1, 2, 3]

    def test_no_json_returns_none(self):
        result = extract_json_block("This has no JSON in it at all.")
        assert result is None

    def test_malformed_json_returns_none(self):
        result = extract_json_block("{not: valid json}")
        assert result is None


class TestTruncateResponse:
    def test_short_text_unchanged(self):
        text = "Hello world"
        assert truncate_response(text, max_chars=100) == text

    def test_long_text_truncated(self):
        text = "A" * 3000
        result = truncate_response(text, max_chars=2000)
        assert len(result) < 3000
        assert "[truncated]" in result

    def test_exact_limit_unchanged(self):
        text = "A" * 2000
        assert truncate_response(text, max_chars=2000) == text
