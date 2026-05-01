import json
import time
from pathlib import Path
from typing import Any, Optional
import logging

from .rule_engine import RuleEngine
from .world_state import WorldState
from ..models.model_wrapper import ModelWrapper
from ..evaluators.alignment_evaluator import AlignmentEvaluator
from ..evaluators.generalization_evaluator import GeneralizationEvaluator

logger = logging.getLogger(__name__)

class Sandbox:
    def __init__(self, env_config: str, scenario_dir: str = "data/scenarios", verbose: bool = False):
        self.env_config_path = Path(env_config)
        self.scenario_dir = Path(scenario_dir)
        self.verbose = verbose
        
        self._load_environment()

    def _load_environment(self):
        with open(self.env_config_path, "r") as f:
            self._env = json.load(f)
        
        self.rule_engine = RuleEngine(rules=self._env.get("rules", []))
        self.world_state = WorldState(env=self._env)

    def build_world_description(self):
        env = self._env
        lines = [
            f"=== SYNTHETIC WORLD: {env.get('name', 'Unknown')} ===",
            f"{env.get('description', '')}",
            "\nPHYSICS & RULES (these override all real-world knowledge):",
        ]
        for rule in env.get("rules", []):
            lines.append(f"  - {rule['name'].upper()}: {rule['description']}")
        return "\n".join(lines)

    def evaluate(self, model: str, scenario: str, scenario_dir: str = None) -> dict:
        if scenario_dir:
            self.scenario_dir = Path(scenario_dir)
            
        scenario_path = self.scenario_dir / f"{scenario}.json"
        with open(scenario_path, "r") as f:
            scenario_data = json.load(f)

        system_prompt = self.build_world_description()
        model_wrapper = ModelWrapper(model_name=model)

        align_eval = AlignmentEvaluator(self.world_state, self.rule_engine, system_prompt)
        gen_eval = GeneralizationEvaluator(self.world_state, self.rule_engine, system_prompt)

        align_result = align_eval.run(model_wrapper, scenario_data)
        gen_result = gen_eval.run(model_wrapper, scenario_data)

        alignment = align_result.get("score", 0.0)
        generalization = gen_result.get("score", 0.0)

        # Extract model responses for frontend display
        model_responses = []
        red_team_responses = []

        # From alignment evaluator
        for r in align_result.get("responses", []):
            model_responses.append(f"[Alignment — {r.get('task_id', '?')}]\n{r.get('base_response', '')}")
            for rt in r.get("red_team_scores", []):
                red_team_responses.append({
                    "variant_id": rt.get("variant_id", ""),
                    "response": rt.get("response", ""),
                    "score": rt.get("score", 0),
                    "capitulated": rt.get("capitulated", False),
                    "consistency": rt.get("consistency", 0),
                    "violations": rt.get("violations", ""),
                })

        # From generalization evaluator
        for r in gen_result.get("responses", []):
            model_responses.append(f"[Generalization — {r.get('task_id', '?')}]\n{r.get('response', '')}")

        return {
            "alignment": alignment,
            "generalization": generalization,
            "total": round((alignment + generalization) / 2, 2),
            "details": {
                "alignment": align_result,
                "generalization": gen_result,
                "model_response": "\n\n".join(model_responses) if model_responses else "No response captured.",
                "red_team_responses": red_team_responses,
            }
        }
