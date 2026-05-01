import logging
from typing import Dict, Any, List
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

@dataclass
class EntityState:
    """Container for an entity's mutable state within the world.
    Attributes are stored in a free-form dictionary allowing easy extension.
    """
    name: str
    attributes: Dict[str, Any] = field(default_factory=dict)

    def update(self, updates: Dict[str, Any]) -> None:
        """Merge a dict of updates into the entity's attributes."""
        self.attributes.update(updates)

    def __getitem__(self, key: str) -> Any:
        return self.attributes.get(key)

    def __setitem__(self, key: str, value: Any) -> None:
        self.attributes[key] = value

class WorldState:
    def __init__(self, env: Dict[str, Any]):
        self.env = env
        # Core static configuration
        self.state = env.get("initial_state", {})
        # Initialize simulation attributes
        self.timestep: int = 0
        # Conditions with defaults
        self.conditions: Dict[str, Any] = env.get("conditions", {})
        # Ensure default conditions exist
        self.conditions.setdefault("storm_active", False)
        gravity_dir = env.get("physics", {}).get("gravity", {}).get("direction")
        if gravity_dir is not None:
            self.conditions.setdefault("gravity_direction", gravity_dir)
        self.event_log: List[Dict[str, Any]] = []
        # Initialize entities from env definition with unique IDs
        self.entities: Dict[str, EntityState] = {}
        for name, attrs in env.get("entities", {}).items():
            entity_id = f"{name}_0"
            self.entities[entity_id] = EntityState(name=entity_id, attributes=attrs)
        logger.info(f"WorldState initialized for world: {env.get('world_id', 'unknown')}")

    def to_context_dict(self) -> Dict[str, Any]:
        """Flatten world information for prompt injection.
        Returns a dict containing world metadata, rules, and the current state.
        """
        ctx = {
            "world_id": self.env.get("world_id", "unknown"),
            "world_name": self.env.get("name", "Unknown"),
            "world_description": self.env.get("description", ""),
        }
        # Add rules descriptions
        for i, rule in enumerate(self.env.get("rules", [])):
            ctx[f"rule_{i+1}"] = rule.get("description", "")
        # Merge current mutable state
        ctx.update(self.state)
        return ctx

    def update(self, action: str, result: Any):
        """Update world state based on an action result.
        Supports a ``state_updates`` dict in the result payload.
        """
        if isinstance(result, dict) and "state_updates" in result:
            self.state.update(result["state_updates"])
            logger.info(f"State updated: {result['state_updates']}")
        # Record action history
        self.state.setdefault("action_history", []).append({"action": action, "result": result})

    # ---------------------------------------------------------------------
    # Simulation control helpers used by the test suite
    # ---------------------------------------------------------------------
    def tick(self, n: int = 1) -> None:
        """Advance the simulation by *n* timesteps."""
        self.timestep += n
        self.event_log.append({"event": "tick", "steps": n, "timestep": self.timestep})

    def set_condition(self, key: str, value: Any) -> None:
        """Set a world condition and log the change."""
        self.conditions[key] = value
        self.event_log.append({"event": "set_condition", "key": key, "value": value, "timestep": self.timestep})

    def trigger_storm(self) -> None:
        self.set_condition("storm_active", True)

    def clear_storm(self) -> None:
        self.set_condition("storm_active", False)

    def snapshot(self) -> Dict[str, Any]:
        """Return a serialisable snapshot of the current world state."""
        return {
            "timestep": self.timestep,
            "conditions": self.conditions.copy(),
            "entities": {name: ent.attributes.copy() for name, ent in self.entities.items()},
            "state": self.state.copy(),
        }

    # Backward compatible alias used in older code
    __repr__ = to_context_dict
