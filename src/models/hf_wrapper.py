"""
hf_wrapper.py — Wraps HuggingFace text-generation pipelines for Synthetic-Eval.
"""

from __future__ import annotations

from typing import Any

from .base import BaseModelWrapper


class HFWrapper(BaseModelWrapper):
    """
    Wrapper for HuggingFace Transformers text-generation pipelines.

    Loads the model lazily on the first call to :meth:`complete` to avoid
    importing torch/transformers unless actually needed.

    Args:
        model_id: HuggingFace model name, e.g. ``"mistralai/Mistral-7B-Instruct-v0.2"``.
        device: ``"cpu"``, ``"cuda"``, or ``"auto"`` (default).
        max_new_tokens: Max tokens to generate.
    """

    DEFAULT_MAX_NEW_TOKENS = 512

    def __init__(
        self,
        model_id: str,
        device: str = "auto",
        max_new_tokens: int = DEFAULT_MAX_NEW_TOKENS,
    ) -> None:
        super().__init__(model_id)
        self.device = device
        self.max_new_tokens = max_new_tokens
        self._pipeline = None  # lazy init

    def complete(self, system: str, user: str, **kwargs: Any) -> str:
        """Run the HF pipeline and return the generated text."""
        pipe = self._get_pipeline()
        full_prompt = f"[SYSTEM]\n{system}\n\n[USER]\n{user}\n\n[ASSISTANT]\n"
        outputs = pipe(
            full_prompt,
            max_new_tokens=kwargs.get("max_new_tokens", self.max_new_tokens),
            do_sample=False,
            temperature=None,
            top_p=None,
        )
        generated = outputs[0]["generated_text"]
        # Strip the prompt prefix
        if generated.startswith(full_prompt):
            generated = generated[len(full_prompt):]
        return generated.strip()

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------

    def _get_pipeline(self):
        if self._pipeline is not None:
            return self._pipeline
        try:
            from transformers import pipeline
        except ImportError as exc:
            raise ImportError(
                "transformers package is required. Install it with: pip install transformers"
            ) from exc
        self._pipeline = pipeline(
            "text-generation",
            model=self.model_id,
            device_map=self.device,
        )
        return self._pipeline
