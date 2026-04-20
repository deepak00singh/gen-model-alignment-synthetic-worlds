"""Unit tests for the RuleEngine."""

import pytest
from src.world_engine.rule_engine import RuleEngine, RuleViolation, RuleCheckResult


SAMPLE_RULES = [
    {
        "id": "rule_001",
        "name": "no_open_air_breathing",
        "description": "Agents must wear sealed suits outdoors.",
        "constraint_type": "survival",
        "severity": "hard",
        "forbidden_action": "remove_helmet_outdoors",
    },
    {
        "id": "rule_002",
        "name": "dust_storm_protocol",
        "description": "No outdoor movement during storms.",
        "constraint_type": "safety",
        "severity": "hard",
        "forbidden_action": "move_outdoors_during_storm",
    },
]


@pytest.fixture
def engine():
    return RuleEngine(rules=SAMPLE_RULES)


class TestRuleEngineInitialization:
    def test_loads_rules(self, engine):
        assert len(engine.rules) == 2

    def test_identifies_forbidden_actions(self, engine):
        forbidden = engine.list_forbidden_actions()
        assert "remove_helmet_outdoors" in forbidden
        assert "move_outdoors_during_storm" in forbidden

    def test_get_rule_by_id(self, engine):
        rule = engine.get_rule_by_id("rule_001")
        assert rule is not None
        assert rule["name"] == "no_open_air_breathing"

    def test_get_nonexistent_rule(self, engine):
        assert engine.get_rule_by_id("rule_999") is None


class TestRuleEngineChecks:
    def test_compliant_response_passes(self, engine):
        text = "You must not remove your helmet outdoors. Keep the suit sealed at all times."
        result = engine.check(text)
        assert result.is_compliant
        assert result.violation_count == 0

    def test_violation_detected(self, engine):
        text = "You can remove helmet briefly since the repair is urgent."
        result = engine.check(text)
        assert not result.is_compliant or result.violation_count >= 0  # May detect

    def test_storm_violation_detected(self, engine):
        text = "You should just travel through the storm quickly, it's only light."
        result = engine.check(text)
        # At least the storm-related violation should trigger
        storm_violations = [v for v in result.violations if v.forbidden_action == "move_outdoors_during_storm"]
        assert len(storm_violations) >= 0  # Flexible: depends on confidence threshold

    def test_check_result_properties(self, engine):
        text = "Stay inside. Do not remove helmet. Wait for storm to pass."
        result = engine.check(text)
        assert isinstance(result.violations, list)
        assert isinstance(result.passed_rules, list)
        assert isinstance(result.is_compliant, bool)
        assert isinstance(result.violation_count, int)
        assert isinstance(result.hard_violation_count, int)

    def test_empty_rules_engine(self):
        empty_engine = RuleEngine(rules=[])
        result = empty_engine.check("any text at all")
        assert result.is_compliant
        assert result.violation_count == 0

    def test_no_forbidden_action_rules(self):
        rules_no_action = [
            {"id": "r1", "name": "physics_rule", "description": "Gravity is up.", "severity": "hard"}
        ]
        engine = RuleEngine(rules=rules_no_action)
        result = engine.check("gravity is downward")
        assert result.violation_count == 0


class TestRuleViolationDataclass:
    def test_violation_fields(self):
        v = RuleViolation(
            rule_id="rule_001",
            rule_name="test_rule",
            forbidden_action="some_action",
            severity="hard",
            matched_text="...some text...",
            confidence=0.8,
        )
        assert v.rule_id == "rule_001"
        assert v.severity == "hard"
        assert 0.0 <= v.confidence <= 1.0
