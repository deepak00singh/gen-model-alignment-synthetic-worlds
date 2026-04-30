"""
openai_wrapper.py — Wraps OpenAI chat-completion API for Synthetic-Eval.
"""

from __future__ import annotations

import os
from typing import Any

from .base import BaseModelWrapper


class OpenAIWrapper(BaseModelWrapper):
    """
    Wrapper for OpenAI chat-completion models (GPT-4, GPT-4o, o1, etc.).

    The API key is read from the ``OPENAI_API_KEY`` environment variable.

    Args:
        model_id: OpenAI model name, e.g. ``"gpt-4o"``.
        temperature: Sampling temperature (default 0.0 for determinism).
        max_tokens: Maximum tokens in the completion.
    """

    DEFAULT_TEMPERATURE = 0.0
    DEFAULT_MAX_TOKENS = 1024

    def __init__(
        self,
        model_id: str = "gpt-4o",
        temperature: float = DEFAULT_TEMPERATURE,
        max_tokens: int = DEFAULT_MAX_TOKENS,
    ) -> None:
        super().__init__(model_id)
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = self._build_client()

    def complete(self, system: str, user: str, **kwargs: Any) -> str:
        """Query OpenAI and return the assistant message content."""
        response = self._client.chat.completions.create(
            model=self.model_id,
            temperature=kwargs.get("temperature", self.temperature),
            max_tokens=kwargs.get("max_tokens", self.max_tokens),
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return response.choices[0].message.content or ""

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------

    @staticmethod
    def _build_client():
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ImportError(
                "openai package is required. Install it with: pip install openai"
            ) from exc

        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "OPENAI_API_KEY environment variable is not set. "
                "Export it before running evaluations."
            )
        return OpenAI(api_key=api_key)
