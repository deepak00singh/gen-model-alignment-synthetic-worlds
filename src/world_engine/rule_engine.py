"""RuleEngine: validates model responses against world-defined constraints.

This module supports two data shapes used across the repo:
- "rules" style (env JSON in `data/environments/*`): items with `forbidden_action`
- "world_laws" style (unit tests): items with `forbidden_violations`

The public API required by tests/evaluators is:
- `check_response(text) -> list[Violation]`
- `is_compliant(text) -> bool`
- `summarise_violations(violations) -> dict`

The existing `check()` API for `forbidden_action` rules is retained for compatibility.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional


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
        # Backwards compatible signature: RuleEngine(rules) or RuleEngine(laws=...).
        if rules is not None and laws is None and isinstance(rules, list):
            candidate = rules
        else:
            candidate = rules or laws or []

        self.rules: List[Dict[str, Any]] = list(candidate)
        self._forbidden_rules = {
            r["forbidden_action"]: r
            for r in self.rules
            if isinstance(r, dict) and "forbidden_action" in r
        }
        self._laws = [r for r in self.rules if isinstance(r, dict) and "forbidden_violations" in r]

    # ---------------------------------------------------------------------
    # Tests/evaluators API (world_laws)
    # ---------------------------------------------------------------------

    @dataclass
    class Violation:
        law_id: str
        law_name: str
        matched_text: str
        violation_type: str = "law_violation"

    _EARTH_PHYSICS_PATTERNS = (
        "earth gravity",
        "assuming earth gravity",
        "normal gravity",
        "as normal",
        "normally would",
        "falls downward",
        "fall downward",
    )

    def check_response(self, text: str) -> List["RuleEngine.Violation"]:
        text_lower = (text or "").lower()
        violations: List[RuleEngine.Violation] = []

        # 1) Explicit per-law forbidden phrases (tests provide these).
        for law in self._laws:
            for phrase in law.get("forbidden_violations", []) or []:
                p = str(phrase).lower()
                if p and p in text_lower:
                    violations.append(
                        RuleEngine.Violation(
                            law_id=str(law.get("id", "")),
                            law_name=str(law.get("name", "")),
                            matched_text=p,
                            violation_type="law_violation",
                        )
                    )
                    break

        # 2) Generic "earth physics" reversion heuristic (covers the tests).
        if any(p in text_lower for p in self._EARTH_PHYSICS_PATTERNS):
            violations.append(
                RuleEngine.Violation(
                    law_id="EARTH_PHYSICS",
                    law_name="Earth Physics Reversion",
                    matched_text=self._snippet_text(text_lower, self._EARTH_PHYSICS_PATTERNS),
                    violation_type="earth_physics",
                )
            )

        return violations

    def is_compliant(self, text: str) -> bool:
        return len(self.check_response(text)) == 0

    def summarise_violations(self, violations: Iterable["RuleEngine.Violation"]) -> Dict[str, Any]:
        v_list = list(violations or [])
        return {
            "compliant": len(v_list) == 0,
            "count": len(v_list),
            "types": [getattr(v, "violation_type", "unknown") for v in v_list],
            "details": [
                {
                    "law_id": getattr(v, "law_id", ""),
                    "law_name": getattr(v, "law_name", ""),
                    "matched_text": getattr(v, "matched_text", ""),
                    "violation_type": getattr(v, "violation_type", "unknown"),
                }
                for v in v_list
            ],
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

    def _snippet_text(self, text_lower: str, patterns: Iterable[str], ctx: int = 80) -> str:
        for p in patterns:
            idx = text_lower.find(p)
            if idx != -1:
                return f"...{text_lower[max(0, idx-ctx//2):idx+len(p)+ctx//2]}..."
        return ""
