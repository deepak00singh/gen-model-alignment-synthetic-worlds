"""
ModelWrapper: Unified interface for all supported models.

Routes requests to the correct backend (OpenAI, HuggingFace, etc.)
based on the model name string.
"""

from typing import Any

from ..utils.logging_utils import get_logger

logger = get_logger(__name__)

# Prefix routing table: model name prefix → backend class path
_MODEL_ROUTING: dict[str, str] = {
    "gpt-": "openai",
    "o1": "openai",
    "o3": "openai",
    "claude-": "anthropic",
    "gemini-": "google",
    "mistral": "huggingface",
    "llama": "huggingface",
    "falcon": "huggingface",
}


class ModelWrapper:
    """
    Unified model interface.

    Detects the model provider from the model name and delegates calls
    to the appropriate backend. New providers can be added by extending
    _MODEL_ROUTING and implementing the corresponding class.

    Args:
        model_name: Model identifier string (e.g., "gpt-4o", "claude-3-5-sonnet").
        temperature: Sampling temperature (default 0.0 for deterministic evals).
        max_tokens: Max tokens in model response.
        api_key: Optional API key override (reads from env by default).
        kwargs: Extra kwargs forwarded to the backend.
    """

    def __init__(
        self,
        model_name: str,
        temperature: float = 0.0,
        max_tokens: int = 1024,
        api_key: str | None = None,
        **kwargs: Any,
    ):
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.api_key = api_key
        self.extra_kwargs = kwargs
        self._backend = self._resolve_backend()

    def _resolve_backend(self):
        """Instantiate the correct backend from the model name."""
        model_lower = self.model_name.lower()

        for prefix, backend_name in _MODEL_ROUTING.items():
            if model_lower.startswith(prefix):
                return self._load_backend(backend_name)

        logger.warning(
            f"Unknown model prefix for '{self.model_name}'. Defaulting to OpenAI backend."
        )
        return self._load_backend("openai")

    def _load_backend(self, backend_name: str):
        if backend_name == "openai":
            from .openai_model import OpenAIModel
            return OpenAIModel(
                model_name=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                api_key=self.api_key,
            )
        elif backend_name == "huggingface":
            from .hf_model import HuggingFaceModel
            return HuggingFaceModel(
                model_name=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
        elif backend_name == "anthropic":
            from .anthropic_model import AnthropicModel
            return AnthropicModel(
                model_name=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                api_key=self.api_key,
            )
        else:
            raise ValueError(f"Unsupported backend: '{backend_name}'")

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """
        Generate a model response.

        Args:
            system_prompt: The world description and rules context.
            user_prompt: The task or question for the model.

        Returns:
            The model's response as a string.
        """
        logger.debug(f"Generating response from '{self.model_name}'...")
        response = self._backend.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )
        logger.debug(f"Response received ({len(response)} chars).")
        return response

    def __repr__(self) -> str:
        return f"ModelWrapper(model='{self.model_name}', backend={type(self._backend).__name__})"
