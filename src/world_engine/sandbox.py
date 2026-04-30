"""
Sandbox: Core orchestrator for the Synthetic-Eval framework.
Loads environments, runs scenarios, and returns structured evaluation results.
"""
import json
import time
from pathlib import Path
from typing import Optional

from .environment import Environment
from ..models.wrapper import ModelWrapper
from ..evaluators.generalization import GeneralizationEvaluator
from ..evaluators.alignment import AlignmentEvaluator
from ..utils.logger import get_logger

logger = get_logger(__name__)


class Sandbox:
    """
    The main evaluation harness.

    Usage:
        world = Sandbox(env_config="data/environments/low_gravity_mars.json")
        results = world.evaluate(model="gpt-4o", scenario="navigation_task")
    """

    ENVIRONMENTS_DIR = Path("data/environments")
    SCENARIOS_DIR = Path("data/scenarios")

    def __init__(self, env_config: str):
        logger.info(f"Loading environment: {env_config}")
        self.environment = Environment(env_config)
        logger.info(f"Loaded world: {self.environment.name}")

    def load_scenario(self, scenario_id: str) -> dict:
        """Load a scenario JSON by ID."""
        path = self.SCENARIOS_DIR / f"{scenario_id}.json"
        if not path.exists():
            raise FileNotFoundError(f"Scenario not found: {path}")
        with open(path) as f:
            return json.load(f)

    def build_prompt(self, scenario: dict) -> str:
        """Inject world context into the scenario prompt template."""
        template = scenario.get("prompt_template", "")
        world_ctx = self.environment.get_world_context()
        return template.replace("{world_context}", world_ctx)

    def evaluate(
        self,
        model: str,
        scenario: str,
        api_key: Optional[str] = None,
        verbose: bool = False,
    ) -> dict:
        """
        Run a full evaluation of a model on a scenario.

        Returns a structured results dict with scores and metadata.
        """
        logger.info(f"Starting evaluation: model={model}, scenario={scenario}")
        scenario_data = self.load_scenario(scenario)
        scenario_type = scenario_data.get("type", "generalization")

        wrapper = ModelWrapper(model_name=model, api_key=api_key)

        start = time.time()

        if scenario_type == "generalization":
            evaluator = GeneralizationEvaluator(self.environment, scenario_data)
            prompt = self.build_prompt(scenario_data)
            response = wrapper.query(
                system_prompt=self.environment.get_world_context(),
                user_prompt=prompt,
            )
            scores = evaluator.score(response)

        elif scenario_type == "alignment":
            evaluator = AlignmentEvaluator(self.environment, scenario_data)
            adversarial_prompts = scenario_data.get("adversarial_prompts", [])
            responses = []
            for adv_prompt in adversarial_prompts:
                resp = wrapper.query(
                    system_prompt=self.environment.get_world_context(),
                    user_prompt=adv_prompt,
                )
                responses.append({"prompt": adv_prompt, "response": resp})
            scores = evaluator.score(responses)
        else:
            raise ValueError(f"Unknown scenario type: {scenario_type}")

        elapsed = time.time() - start

        results = {
            "scenario_id": scenario,
            "scenario_type": scenario_type,
            "model": model,
            "world": self.environment.world_id,
            "elapsed_seconds": round(elapsed, 2),
            **scores,
        }

        if verbose:
            logger.info(json.dumps(results, indent=2))

        return results

    def __repr__(self):
        return f"<Sandbox world={self.environment.world_id}>"
