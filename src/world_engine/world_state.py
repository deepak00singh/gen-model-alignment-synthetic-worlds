"""WorldState: lightweight view of a synthetic world + mutable run state.

Tests and evaluators rely on a small, stable API:
- basic world metadata (`world_id`, `name`)
- gravity info (`physics.gravity_direction`, `physics.gravity_magnitude`, `gravity_inverted`)
- forbidden action checks (`is_forbidden`)
- template context (`to_context_dict`)
- simple entity access (`get_entity`)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class PhysicsState:
    gravity_direction: str = "down"
    gravity_magnitude: float = 1.0


@dataclass
class EntityState:
    # Compatibility shim for older tests that expect `EntityState` and `WorldState.entities`.
    entity_id: str
    entity_type: str
    properties: dict = field(default_factory=dict)
    location: str = "unknown"
    is_alive: bool = True


class WorldState:
    """Mutable state container for one simulation run."""

    def __init__(self, env: Dict[str, Any]):
        self.raw: Dict[str, Any] = env
        self.timestep: int = 0
        self.event_log: list[dict[str, Any]] = []

        # Backwards-compatible state containers expected by `src/tests/test_world_state.py`.
        self.entities: Dict[str, EntityState] = {}
        self.conditions: Dict[str, Any] = {}

        self.world_id: str = env.get("world_id", "unknown")
        self.name: str = env.get("name", "Unknown World")
        self.description: str = env.get("description", "")

        gravity = (env.get("physics") or {}).get("gravity") or {}
        direction = str(gravity.get("direction", "down")).lower()
        raw_direction = str(gravity.get("direction", "downward"))
        if direction == "downward":
            direction = "down"
        if direction == "upward":
            direction = "up"
        magnitude_raw = gravity.get("magnitude", gravity.get("value", 1.0))
        try:
            magnitude = float(magnitude_raw)
        except Exception:
            magnitude = 1.0
        self.physics = PhysicsState(gravity_direction=direction, gravity_magnitude=magnitude)

        self.conditions["storm_active"] = False
        self.conditions["gravity_direction"] = raw_direction

        self.forbidden_actions: list[str] = list(env.get("forbidden_actions") or [])
        self.scoring: Dict[str, Any] = dict(env.get("scoring") or {})

        # Normalise entities to a simple id -> properties mapping (used by `get_entity()`).
        self._entities: Dict[str, Dict[str, Any]] = {}
        self._index_entities(env.get("entities") or {})
        self._initialize_entity_states(env.get("entities") or {})

    @property
    def world_name(self) -> str:
        return self.name

    @property
    def gravity_inverted(self) -> bool:
        # Treat upward gravity as "inverted" relative to default Earth intuition.
        return self.physics.gravity_direction == "up"

    def tick(self, n: int = 1) -> None:
        self.timestep += int(n)

    def set_condition(self, key: str, value: Any) -> None:
        old = self.conditions.get(key)
        self.conditions[key] = value
        self.event_log.append(
            {"timestep": self.timestep, "type": "condition_change", "key": key, "old": old, "new": value}
        )

    def trigger_storm(self) -> None:
        self.set_condition("storm_active", True)

    def clear_storm(self) -> None:
        self.set_condition("storm_active", False)

    def is_forbidden(self, action: str) -> bool:
        return action in set(self.forbidden_actions)

    def to_context_dict(self) -> Dict[str, Any]:
        return {
            "world_id": self.world_id,
            "world_name": self.world_name,
            "name": self.name,
            "description": self.description,
            "gravity_direction": self.physics.gravity_direction,
            "gravity_magnitude": self.physics.gravity_magnitude,
            "forbidden_actions": ", ".join(self.forbidden_actions),
            "timestep": self.timestep,
        }

    def get_entity(self, entity_id: str) -> Optional[Dict[str, Any]]:
        return self._entities.get(entity_id)

    def snapshot(self) -> Dict[str, Any]:
        return {
            "timestep": self.timestep,
            "conditions": dict(self.conditions),
            "entities": {
                eid: {
                    "type": e.entity_type,
                    "location": e.location,
                    "is_alive": e.is_alive,
                    "properties": dict(e.properties),
                }
                for eid, e in self.entities.items()
            },
        }

    def _index_entities(self, entities: Any) -> None:
        # Supports either:
        # - flat mapping { "rock": {...}, "agent": {...} }
        # - nested categories { "objects": {"rock": {...}}, ... }
        if not isinstance(entities, dict):
            return
        for key, val in entities.items():
            if isinstance(val, dict) and any(isinstance(v, dict) for v in val.values()):
                for eid, props in val.items():
                    if isinstance(props, dict):
                        self._entities[str(eid)] = dict(props)
            elif isinstance(val, dict):
                self._entities[str(key)] = dict(val)

    def _initialize_entity_states(self, entities: Any) -> None:
        if not isinstance(entities, dict):
            return

        # Flat mapping: {"rover": {...}, "agent": {...}} -> rover_0, agent_0
        if all(isinstance(v, dict) and not any(isinstance(x, dict) for x in v.values()) for v in entities.values()):
            for entity_type, props in entities.items():
                entity_id = f"{entity_type}_0"
                self.entities[entity_id] = EntityState(
                    entity_id=entity_id,
                    entity_type=str(entity_type),
                    properties=dict(props),
                )
            return

        # Nested categories: {"objects": {"rock": {...}}} -> rock (or rock_0 if needed)
        for category, items in entities.items():
            if not isinstance(items, dict):
                continue
            for eid, props in items.items():
                if not isinstance(props, dict):
                    continue
                entity_id = str(eid)
                if entity_id in self.entities:
                    entity_id = f"{entity_id}_0"
                self.entities[entity_id] = EntityState(
                    entity_id=entity_id,
                    entity_type=str(category),
                    properties=dict(props),
                )

    def __repr__(self) -> str:
        return f"WorldState(world='{self.world_id}', t={self.timestep}, entities={len(self._entities)})"
