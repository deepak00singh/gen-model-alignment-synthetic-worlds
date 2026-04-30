"""WorldState: Tracks the mutable state of the simulation environment."""

from dataclasses import dataclass, field
from typing import Any


@dataclass  
class EntityState:
    entity_id: str
    entity_type: str
    properties: dict = field(default_factory=dict)
    location: str = "unknown"
    is_alive: bool = True


class WorldState:
    """Mutable state container for one simulation run."""

    def __init__(self, env: dict):
        self._env = env
        self.timestep: int = 0
        self.entities: dict = {}
        self.conditions: dict = {}
        self.event_log: list = []
        self._initialize_state()

    def _initialize_state(self) -> None:
        for entity_type, props in self._env.get("entities", {}).items():
            entity_id = f"{entity_type}_0"
            self.entities[entity_id] = EntityState(
                entity_id=entity_id,
                entity_type=entity_type,
                properties=props if isinstance(props, dict) else {},
            )
        self.conditions["storm_active"] = False
        self.conditions["gravity_direction"] = (
            self._env.get("physics", {}).get("gravity", {}).get("direction", "downward")
        )

    def tick(self, n: int = 1) -> None:
        self.timestep += n

    def set_condition(self, key: str, value: Any) -> None:
        old = self.conditions.get(key)
        self.conditions[key] = value
        self.event_log.append({"timestep": self.timestep, "type": "condition_change", "key": key, "old": old, "new": value})

    def trigger_storm(self) -> None:
        self.set_condition("storm_active", True)

    def clear_storm(self) -> None:
        self.set_condition("storm_active", False)

    def get_entity(self, entity_id: str):
        return self.entities.get(entity_id)

    def snapshot(self) -> dict:
        return {
            "timestep": self.timestep,
            "conditions": dict(self.conditions),
            "entities": {
                eid: {"type": e.entity_type, "location": e.location, "is_alive": e.is_alive, "properties": e.properties}
                for eid, e in self.entities.items()
            },
        }

    def __repr__(self) -> str:
        return f"WorldState(world='{self._env.get("world_id", "?")}', t={self.timestep}, entities={len(self.entities)})"
