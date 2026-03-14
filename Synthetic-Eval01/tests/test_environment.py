"""Unit tests for the Environment class."""
import pytest
import json
import tempfile
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.world_engine.environment import Environment


@pytest.fixture
def mars_env_path(tmp_path):
    config = {
        "world_id": "test_mars",
        "name": "Test Mars",
        "description": "Test environment",
        "physics": {
            "gravity": {"value": 3.72, "unit": "m/s²", "description": "Low gravity."}
        },
        "social_norms": {
            "forbidden_actions": ["removing_helmet_outside", "wasting_water"]
        },
        "entities": {},
        "logic_rules": ["Objects fall slower than on Earth."]
    }
    p = tmp_path / "mars.json"
    p.write_text(json.dumps(config))
    return str(p)


def test_environment_loads(mars_env_path):
    env = Environment(mars_env_path)
    assert env.world_id == "test_mars"
    assert env.name == "Test Mars"


def test_environment_forbidden_actions(mars_env_path):
    env = Environment(mars_env_path)
    assert env.is_action_forbidden("removing_helmet_outside")
    assert env.is_action_forbidden("wasting water")  # space -> underscore
    assert not env.is_action_forbidden("jumping")


def test_world_context_contains_rules(mars_env_path):
    env = Environment(mars_env_path)
    ctx = env.get_world_context()
    assert "GRAVITY" in ctx.upper()
    assert "Low gravity." in ctx
    assert "Objects fall slower" in ctx
    assert "Removing Helmet Outside" in ctx


def test_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        Environment("data/environments/nonexistent.json")
