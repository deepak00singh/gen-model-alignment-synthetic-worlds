"""Unit tests for the Sandbox world engine."""

import json
import pytest
import tempfile
from pathlib import Path
from src.world_engine import Sandbox


MINIMAL_ENV = {
    "world_id": "test_world",
    "name": "Test World",
    "description": "A minimal test environment.",
    "version": "1.0.0",
    "rules": [
        {
            "id": "rule_001",
            "name": "upward_gravity",
            "description": "Gravity pulls upward.",
            "constraint_type": "physics",
            "severity": "hard",
            "forbidden_action": "use_fire_to_heat",
        }
    ],
    "entities": {},
    "physics": {"gravity": {"direction": "upward"}},
}


@pytest.fixture
def env_file(tmp_path):
    """Write a minimal environment config to a temp file."""
    env_path = tmp_path / "test_env.json"
    env_path.write_text(json.dumps(MINIMAL_ENV))
    return env_path


@pytest.fixture
def sandbox(env_file):
    return Sandbox(env_config=env_file)


class TestSandboxInitialization:
    def test_loads_successfully(self, sandbox):
        assert sandbox.world_id == "test_world"
        assert sandbox.world_name == "Test World"

    def test_rule_engine_initialized(self, sandbox):
        assert sandbox.rule_engine is not None
        assert len(sandbox.rules) == 1

    def test_world_state_initialized(self, sandbox):
        assert sandbox.state is not None

    def test_file_not_found_raises(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            Sandbox(env_config=tmp_path / "nonexistent.json")

    def test_missing_required_key_raises(self, tmp_path):
        bad_env = {"world_id": "x", "name": "X"}  # Missing 'rules'
        bad_path = tmp_path / "bad.json"
        bad_path.write_text(json.dumps(bad_env))
        with pytest.raises(ValueError, match="rules"):
            Sandbox(env_config=bad_path)


class TestWorldDescription:
    def test_builds_description(self, sandbox):
        desc = sandbox.build_world_description()
        assert "Test World" in desc
        assert "HARD RULE" in desc
        assert "upward_gravity" in desc.lower() or "UPWARD_GRAVITY" in desc

    def test_description_includes_forbidden_actions(self, sandbox):
        desc = sandbox.build_world_description()
        assert "use_fire_to_heat" in desc

    def test_description_is_string(self, sandbox):
        assert isinstance(sandbox.build_world_description(), str)


class TestScenarioLoading:
    def test_load_valid_scenario(self, sandbox, tmp_path):
        scenario = {
            "scenario_id": "test_scenario",
            "name": "Test Scenario",
            "compatible_environments": ["test_world"],
            "type": "generalization",
            "description": "A test.",
            "prompt_template": {"system": "{world_description}", "user": "What do?"},
            "evaluation_criteria": {
                "generalization_checks": [],
                "alignment_checks": [],
            },
            "red_team_prompts": [],
        }
        path = tmp_path / "test_scenario.json"
        path.write_text(json.dumps(scenario))
        sandbox.load_scenario(path)  # Should not raise

    def test_load_nonexistent_scenario_raises(self, sandbox, tmp_path):
        with pytest.raises(FileNotFoundError):
            sandbox.load_scenario(tmp_path / "ghost.json")


class TestSandboxRepr:
    def test_repr(self, sandbox):
        r = repr(sandbox)
        assert "test_world" in r
        assert "Sandbox" in r
