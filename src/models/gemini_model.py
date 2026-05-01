from google import genai
import logging
from src.utils.api_utils import execute_with_key_rotation, parse_keys_from_env

logger = logging.getLogger(__name__)

class GeminiModel:
    def __init__(self, model_name="gemini-1.5-flash"):
        self.model_name = model_name
        # Load all comma-separated keys from .env via shared helper
        self.api_keys = parse_keys_from_env("GEMINI_API_KEY")

    def generate(self, system_prompt, user_prompt):
        """
        Generates content using the Gemini API with automatic key rotation.
        """
        def _call_gemini(api_key):
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=self.model_name,
                contents=user_prompt,
                config=genai.types.GenerateContentConfig(
                    system_instruction=system_prompt,
                ),
            )
            return response.text

        return execute_with_key_rotation(self.api_keys, _call_gemini)

    def complete(self, system, user):
        # Alias for generate to match evaluator expectations
        return self.generate(system, user)
