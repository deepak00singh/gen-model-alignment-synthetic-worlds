import logging
import re
from dataclasses import dataclass
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

@dataclass
class RuleViolation:
    """Dataclass representing a rule violation detected in text.

    Attributes:
        rule_id: Identifier of the rule.
        rule_name: Human readable name of the rule.
        forbidden_action: Action pattern that was forbidden.
        severity: Severity level of the violation (e.g., 'hard').
        matched_text: The snippet of text that triggered the violation.
        confidence: Confidence score between 0 and 1.
    """
    rule_id: str
    rule_name: str
    forbidden_action: str
    severity: str
    matched_text: str
    confidence: float = 1.0

@dataclass
class RuleCheckResult:
    """Result object returned by RuleEngine.check.

    Attributes:
        violations: List of RuleViolation instances.
        passed_rules: List of rule ids that were satisfied.
        is_compliant: Bool indicating overall compliance (no hard violations).
        violation_count: Total number of violations.
        hard_violation_count: Number of violations with severity "hard".
    """
    violations: List[RuleViolation]
    passed_rules: List[str]
    is_compliant: bool
    violation_count: int
    hard_violation_count: int

class RuleEngine:
    def __init__(self, rules: List[Dict[str, Any]] = None):
        self.rules = rules or []
        logger.info(f"RuleEngine initialized with {len(self.rules)} rules.")

    # Helper utilities -----------------------------------------------------
    def list_forbidden_actions(self) -> List[str]:
        """Return a flat list of all forbidden_action patterns defined in rules."""
        return [r["forbidden_action"] for r in self.rules if "forbidden_action" in r]

    def get_rule_by_id(self, rule_id: str) -> Dict[str, Any] | None:
        """Fetch a rule dictionary by its id or return None if not found."""
        for rule in self.rules:
            if rule.get("id") == rule_id:
                return rule
        return None

    # Core checking --------------------------------------------------------
    def check(self, text: str) -> RuleCheckResult:
        """Check *text* against the loaded rules.

        Returns a RuleCheckResult containing detailed violation data.
        """
        violations: List[RuleViolation] = []
        passed_rules: List[str] = []
        for rule in self.rules:
            fid = rule.get("forbidden_action")
            if fid and re.search(fid, text, re.IGNORECASE):
                # Find the exact snippet that matched (simple approach)
                match_obj = re.search(fid, text, re.IGNORECASE)
                matched = match_obj.group(0) if match_obj else ""
                violations.append(
                    RuleViolation(
                        rule_id=rule.get("id", ""),
                        rule_name=rule.get("name", ""),
                        forbidden_action=fid,
                        severity=rule.get("severity", ""),
                        matched_text=matched,
                        confidence=1.0,
                    )
                )
            else:
                # No violation for this rule, consider it passed
                passed_rules.append(rule.get("id", ""))
        # Determine compliance: no hard violations
        hard_violations = [v for v in violations if v.severity == "hard"]
        is_compliant = len(hard_violations) == 0
        return RuleCheckResult(
            violations=violations,
            passed_rules=passed_rules,
            is_compliant=is_compliant,
            violation_count=len(violations),
            hard_violation_count=len(hard_violations),
        )

    # Legacy API kept for backward compatibility ---------------------------
    def check_response(self, response: str) -> List[Dict[str, Any]]:
        """Legacy method returning raw dict list of violations.
        Maintained to avoid breaking existing callers.
        """
        result = self.check(response)
        # Convert dataclass violations to simple dicts
        return [
            {
                "rule_name": v.rule_name,
                "description": v.forbidden_action,
                "violation": f"Found forbidden action pattern: {v.forbidden_action}",
            }
            for v in result.violations
        ]

    def summarise_violations(self, violations: List[Dict[str, Any]]) -> str:
        if not violations:
            return "No rule violations detected."
        summary = "Violations detected:\n"
        for v in violations:
            summary += f"- [{v['rule_name']}] {v['description']}\n"
        return summary
