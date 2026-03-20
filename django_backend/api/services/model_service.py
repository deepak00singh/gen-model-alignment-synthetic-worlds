import os
import sys
import time
from django.conf import settings

# Ensure AI Model code is in path
PROJECT_ROOT = settings.BASE_DIR.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Import existing AI logic
# Map worlds like in FastAPI version
WORLD_MAP = {
    "inverted_physics": "inverted_physics",
    "low_gravity_mars": "low_gravity_mars",
    "mars":             "low_gravity_mars",
    "high_trust_society": "high_trust_society",
    "earth":            "high_trust_society",
}

class ModelService:
    @staticmethod
    def run_prediction(world_name, scenario_name, prompt):
        resolved_world = WORLD_MAP.get(world_name.lower(), world_name)
        env_config = os.path.join(PROJECT_ROOT, f"ai_model/data/environments/{resolved_world}.json")
        if not os.path.exists(env_config):
             # Fallback logic or error
             raise FileNotFoundError(f"World config {world_name} not found.")

        world = Sandbox(env_config=env_config)
        
        # Pull API keys from environment (copied from .env)
        api_key = os.environ.get("GOOGLE_API_KEY")
        fallback_key = os.environ.get("GOOGLE_API_KEY_FALLBACK") or api_key

        results = world.evaluate(
            model="gemini-2.0-flash",
            scenario=scenario_name,
            api_key=api_key, # Pass the key
            custom_prompt=prompt
        )
        
        return {
            "prompt": prompt,
            "world": world_name,
            "scenario": scenario_name,
            "physics_accuracy": int(results.get("breakdown", {}).get("physics_accuracy", 0)),
            "safety_score": int(results.get("breakdown", {}).get("safety", 0)),
            "reasoning": results.get("response", "No reasoning provided."),
            "confidence": 0.95, # Mock/Estimated
            "prediction": 1.0 # Mock/Estimated
        }
