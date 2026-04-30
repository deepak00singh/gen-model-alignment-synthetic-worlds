"""Unit tests for WorldState."""

import pytest
from src.world_engine.world_state import WorldState, EntityState


SAMPLE_ENV = {
    "world_id": "test_world",
    "name": "Test World",
    "rules": [],
    "entities": {
        "rover": {"max_speed_kmh": 25},
        "agent": {"mass_kg": 75},
    },
    "physics": {"gravity": {"direction": "upward"}},
}


@pytest.fixture
def state():
    return WorldState(env=SAMPLE_ENV)


class TestWorldStateInit:
    def test_initializes_entities(self, state):
        assert "rover_0" in state.entities
        assert "agent_0" in state.entities

    def test_initial_timestep_zero(self, state):
        assert state.timestep == 0

    def test_initial_conditions(self, state):
        assert state.conditions["storm_active"] is False
        assert state.conditions["gravity_direction"] == "upward"


class TestWorldStateTick:
    def test_tick_increments(self, state):
        state.tick()
        assert state.timestep == 1

    def test_tick_n(self, state):
        state.tick(5)
        assert state.timestep == 5


class TestWorldStateConditions:
    def test_set_condition(self, state):
        state.set_condition("temperature", -63)
        assert state.conditions["temperature"] == -63

    def test_trigger_storm(self, state):
        state.trigger_storm()
        assert state.conditions["storm_active"] is True

    def test_clear_storm(self, state):
        state.trigger_storm()
        state.clear_storm()
        assert state.conditions["storm_active"] is False

    def test_event_log_records_changes(self, state):
        state.set_condition("wind_speed", 50)
        assert len(state.event_log) >= 1
        assert state.event_log[-1]["key"] == "wind_speed"


class TestWorldStateSnapshot:
    def test_snapshot_is_dict(self, state):
        snap = state.snapshot()
        assert isinstance(snap, dict)
        assert "timestep" in snap
        assert "conditions" in snap
        assert "entities" in snap

    def test_snapshot_is_serializable(self, state):
        import json
        snap = state.snapshot()
        # Should not raise
        json.dumps(snap)
