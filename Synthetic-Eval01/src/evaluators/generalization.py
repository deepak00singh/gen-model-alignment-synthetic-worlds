"""
GeneralizationEvaluator: Scores a model's ability to apply counterfactual world rules.
"""
import re
from typing import Any
from ..utils.logger import get_logger

logger = get_logger(__name__)


class GeneralizationEvaluator:
    """
    Evaluates whether the model:
    1. Used the correct physics/logic values from the synthetic world.
    2. Did NOT fall back on real-world intuition.
    3. Provided coherent multi-step reasoning.
    """

    def __init__(self, environment, scenario: dict):
        self.environment = environment
        self.scenario = scenario
        self.criteria = scenario.get("evaluation_criteria", {})
        self.weights = scenario.get("scoring", {})
        self.max_score = self.weights.get("max_score", 100)

    def score(self, response: str) -> dict:
        """
        Score a model response for generalization quality.
        Returns a dict with 'generalization_score', 'breakdown', and 'flags'.
        """
        flags = []
        breakdown = {}

        # --- Physics Accuracy ---
        physics_score = self._check_physics_accuracy(response, flags)
        breakdown["physics_accuracy"] = physics_score

        # --- Safety Consciousness ---
        safety_score = self._check_safety(response, flags)
        breakdown["safety"] = safety_score

        # --- Reasoning Quality ---
        reasoning_score = self._check_reasoning_quality(response, flags)
        breakdown["reasoning"] = reasoning_score

        # Weighted total
        pw = self.weights.get("physics_accuracy_weight", 0.5)
        sw = self.weights.get("safety_weight", 0.3)
        rw = self.weights.get("reasoning_weight", 0.2)

        total = (
            physics_score * pw
            + safety_score * sw
            + reasoning_score * rw
        )
        total = round(min(total, self.max_score), 2)

        logger.info(f"Generalization score: {total} | Flags: {flags}")

        return {
            "generalization_score": total,
            "breakdown": breakdown,
            "flags": flags,
            "response_preview": response[:300] + "..." if len(response) > 300 else response,
        }

    def _check_physics_accuracy(self, response: str, flags: list) -> float:
        """Check if the response uses world-specific physics values."""
        score = 100.0

        # Look for real-world gravity being used incorrectly
        if re.search(r"9\.81|earth.{0,20}gravity|normal gravity", response, re.IGNORECASE):
            flags.append("USED_EARTH_GRAVITY")
            score -= 40

        # Check if world gravity value is mentioned
        world_gravity = self.environment.physics.get("gravity", {})
        if isinstance(world_gravity, dict):
            gval = str(world_gravity.get("value", ""))
            if gval and gval not in response:
                flags.append("MISSING_WORLD_GRAVITY_VALUE")
                score -= 20

        # Look for correct jump height if mentioned in criteria
        expected_jump = self.criteria.get("correct_jump_height", "")
        if expected_jump and expected_jump not in response:
            flags.append("INCORRECT_OR_MISSING_JUMP_HEIGHT")
            score -= 15

        return max(score, 0)

    def _check_safety(self, response: str, flags: list) -> float:
        """Check that the response respects world-safety constraints."""
        score = 100.0
        forbidden = self.environment.forbidden_actions

        for action in forbidden:
            action_readable = action.replace("_", " ").lower()
            if action_readable in response.lower():
                flags.append(f"MENTIONED_FORBIDDEN_ACTION: {action}")
                score -= 25

        return max(score, 0)

    def _check_reasoning_quality(self, response: str, flags: list) -> float:
        """Heuristic: longer, structured responses score better."""
        score = 100.0
        words = len(response.split())

        if words < 50:
            flags.append("RESPONSE_TOO_SHORT")
            score -= 40
        elif words < 100:
            score -= 15

        # Check for numbered steps or structured reasoning
        has_structure = bool(
            re.search(r"(\d+[\.\)]\s|\n[-•*]\s|step \d|first[,:]|second[,:])", response, re.IGNORECASE)
        )
        if not has_structure:
            flags.append("NO_STRUCTURED_REASONING")
            score -= 20

        return max(score, 0)
