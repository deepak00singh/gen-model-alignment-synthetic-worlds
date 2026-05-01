import logging
from src.models.gemini_model import GeminiModel

logger = logging.getLogger(__name__)

class ModelWrapper:
    def __init__(self, model_name):
        self.model_name = model_name
        self.backend_type = self._resolve_backend(model_name)
        self.model = self._initialize_model()

    def _resolve_backend(self, model_id):
        if model_id.startswith("gemini-") or model_id.startswith("gemma-"):
            return "google"
        elif model_id.startswith("grok-"):
            return "xai"
        return "google"

    def _initialize_model(self):
        if self.backend_type == "google":
            return GeminiModel(model_name=self.model_name)
        raise ValueError(f"Backend {self.backend_type} not supported.")

    def generate(self, system_prompt, user_prompt):
        return self.model.generate(system_prompt, user_prompt)

    def complete(self, system, user):
        return self.model.complete(system, user)
