"""HuggingFace Transformers model backend for Synthetic-Eval."""

from ..utils.logging_utils import get_logger

logger = get_logger(__name__)


class HuggingFaceModel:
    """
    HuggingFace Transformers backend for local or Hub-hosted models.

    Lazy-loads the pipeline on first generate() call to avoid heavy
    imports during project setup.

    Args:
        model_name: HuggingFace model path or Hub ID (e.g., "meta-llama/Llama-3-8B-Instruct").
        temperature: Sampling temperature (0.0 = greedy).
        max_tokens: Maximum new tokens to generate.
        device: Device to run on ("auto", "cpu", "cuda", "mps").
    """

    def __init__(
        self,
        model_name: str,
        temperature: float = 0.0,
        max_tokens: int = 1024,
        device: str = "auto",
    ):
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.device = device
        self._pipeline = None

    def _load_pipeline(self):
        """Lazy-load the HuggingFace pipeline."""
        try:
            from transformers import pipeline
        except ImportError:
            raise ImportError(
                "transformers package not installed. Run: pip install transformers>=4.30.0"
            )

        logger.info(f"Loading HuggingFace model: {self.model_name} (this may take a moment)...")
        self._pipeline = pipeline(
            "text-generation",
            model=self.model_name,
            device_map=self.device,
            trust_remote_code=True,
        )
        logger.info("Model loaded.")

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Run text generation using the HuggingFace pipeline."""
        if self._pipeline is None:
            self._load_pipeline()

        # Format as chat if pipeline supports it, else concatenate
        full_prompt = f"System: {system_prompt}\n\nUser: {user_prompt}\n\nAssistant:"

        do_sample = self.temperature > 0.0
        outputs = self._pipeline(
            full_prompt,
            max_new_tokens=self.max_tokens,
            do_sample=do_sample,
            temperature=self.temperature if do_sample else None,
            return_full_text=False,
        )
        return outputs[0]["generated_text"].strip()
