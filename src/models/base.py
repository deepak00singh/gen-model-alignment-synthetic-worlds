"""
base.py — Abstract base class for all model wrappers in Synthetic-Eval.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class BaseModelWrapper(ABC):
    """
    Minimal interface every model wrapper must implement.

    Subclasses handle provider-specific authentication, rate-limiting,
    and response parsing — callers only interact with :meth:`complete`.
    """

    def __init__(self, model_id: str) -> None:
        self.model_id = model_id

    @property
    def name(self) -> str:
        return self.model_id

    @abstractmethod
    def complete(self, system: str, user: str, **kwargs) -> str:
        """
        Send a chat completion request and return the response as plain text.

        Args:
            system: The system-role context message.
            user: The user-role prompt.
            **kwargs: Provider-specific overrides (temperature, max_tokens, etc.)

        Returns:
            The model's text response as a string.
        """
        ...

    def __repr__(self) -> str:  # pragma: no cover
        return f"{self.__class__.__name__}(model_id={self.model_id!r})"
