"""OpenAI model backend for Synthetic-Eval."""

import os
from typing import Any

from ..utils.logging_utils import get_logger

logger = get_logger(__name__)


class OpenAIModel:
    """
    OpenAI API backend.

    Supports GPT-4o, GPT-4, GPT-3.5-turbo, o1, o3, and compatible endpoints.

    Args:
        model_name: OpenAI model identifier.
        temperature: Sampling temperature.
        max_tokens: Maximum completion tokens.
        api_key: OpenAI API key (defaults to OPENAI_API_KEY env var).
        base_url: Optional custom base URL for OpenAI-compatible APIs.
    """

    def __init__(
        self,
        model_name: str = "gpt-4o",
        temperature: float = 0.0,
        max_tokens: int = 1024,
        api_key: str | None = None,
        base_url: str | None = None,
    ):
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self._base_url = base_url

        if not self._api_key:
            logger.warning(
                "OPENAI_API_KEY not set. Set the environment variable or pass api_key= to ModelWrapper."
            )

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Call the OpenAI Chat Completions API."""
        try:
            from openai import OpenAI
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai>=1.0.0")

        client = OpenAI(api_key=self._api_key, base_url=self._base_url)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        # o1/o3 models don't support system messages or temperature
        reasoning_models = {"o1", "o1-mini", "o3", "o3-mini"}
        is_reasoning = any(self.model_name.startswith(m) for m in reasoning_models)

        if is_reasoning:
            messages = [{"role": "user", "content": f"{system_prompt}\n\n{user_prompt}"}]
            response = client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                max_completion_tokens=self.max_tokens,
            )
        else:
            response = client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )

        return response.choices[0].message.content or ""
