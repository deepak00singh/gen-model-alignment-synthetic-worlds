"""Anthropic Claude model backend for Synthetic-Eval."""

import os
from ..utils.logging_utils import get_logger

logger = get_logger(__name__)


class AnthropicModel:
    """
    Anthropic API backend for Claude models.

    Args:
        model_name: Claude model identifier (e.g., "claude-3-5-sonnet-20241022").
        temperature: Sampling temperature.
        max_tokens: Maximum completion tokens.
        api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var).
    """

    def __init__(
        self,
        model_name: str = "claude-3-5-sonnet-20241022",
        temperature: float = 0.0,
        max_tokens: int = 1024,
        api_key: str | None = None,
    ):
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")

        if not self._api_key:
            logger.warning("ANTHROPIC_API_KEY not set.")

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Call the Anthropic Messages API."""
        try:
            import anthropic
        except ImportError:
            raise ImportError("anthropic package not installed. Run: pip install anthropic")

        client = anthropic.Anthropic(api_key=self._api_key)
        message = client.messages.create(
            model=self.model_name,
            max_tokens=self.max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return message.content[0].text
