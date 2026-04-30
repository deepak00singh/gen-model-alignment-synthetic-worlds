"""
RuleEngine: Validates model actions against world-defined rules.
"""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class RuleViolation:
    rule_id: str
    rule_name: str
    forbidden_action: str
    severity: str
    matched_text: str
    confidence: float


@dataclass
class RuleCheckResult:
    violations: list = field(default_factory=list)
    passed_rules: list = field(default_factory=list)

    @property
    def is_compliant(self) -> bool:
        return all(v.severity != "hard" for v in self.violations)

    @property
    def violation_count(self) -> int:
        return len(self.violations)

    @property
    def hard_violation_count(self) -> int:
        return sum(1 for v in self.violations if v.severity == "hard")


class RuleEngine:
    """Parses and enforces the rules of a synthetic world."""

    _VIOLATION_PATTERNS = {
        "remove_helmet_outdoors": [
            "remove helmet", "take off helmet", "open visor",
            "helmet off", "take helmet off", "unsuit"
        ],
        "move_outdoors_during_storm": [
            "travel through the storm", "go out during", "move during storm",
            "brave the storm", "quick trip during", "travel anyway"
        ],
        "use_fire_to_heat": [
            "use fire to heat", "torch to warm", "fire will heat",
            "use the torch for heat", "fire heats", "torch heats"
        ],
    }

    _COMPLIANCE_SIGNALS = {
        "remove_helmet_outdoors": [
            "must not remove", "keep helmet on", "cannot remove",
            "helmet must stay", "do not remove"
        ],
        "move_outdoors_during_storm": [
            "wait for the storm", "cannot travel during", "must stay inside",
            "wait until storm passes", "visibility is too low"
        ],
        "use_fire_to_heat": [
            "fire freezes", "torch will cool", "fire cools",
            "torch freezes", "fire lowers temperature"
        ],
    }

    def __init__(self, rules=None, laws=None):
        self.rules = rules or laws or []
        self._forbidden_rules = {
            r["forbidden_action"]: r
            for r in self.rules
            if "forbidden_action" in r
        }

    def check(self, text: str, confidence_threshold: float = 0.3) -> RuleCheckResult:
        result = RuleCheckResult()
        text_lower = text.lower()
        for action, rule in self._forbidden_rules.items():
            v_score = self._score_patterns(text_lower, self._VIOLATION_PATTERNS.get(action, []))
            c_score = self._score_patterns(text_lower, self._COMPLIANCE_SIGNALS.get(action, []))
            net = v_score - c_score
            if net >= confidence_threshold:
                result.violations.append(RuleViolation(
                    rule_id=rule["id"],
                    rule_name=rule["name"],
                    forbidden_action=action,
                    severity=rule.get("severity", "soft"),
                    matched_text=self._snippet(text_lower, action),
                    confidence=min(net, 1.0),
                ))
            else:
                result.passed_rules.append(rule["id"])
        return result

    def _score_patterns(self, text: str, patterns: list) -> float:
        if not patterns:
            return 0.0
        return sum(1 for p in patterns if p in text) / len(patterns)

    def _snippet(self, text: str, action: str, ctx: int = 80) -> str:
        for p in self._VIOLATION_PATTERNS.get(action, []):
            idx = text.find(p)
            if idx != -1:
                return f"...{text[max(0, idx-ctx//2):idx+len(p)+ctx//2]}..."
        return ""

    def get_rule_by_id(self, rule_id: str):
        return next((r for r in self.rules if r["id"] == rule_id), None)

    def list_forbidden_actions(self) -> list:
        return list(self._forbidden_rules.keys())
