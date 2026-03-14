"""
Environment: Parses and holds synthetic world definitions from JSON/YAML configs.
"""
import json
from pathlib import Path
from typing import Any


class Environment:
    """
    Loads and validates a synthetic world definition.
    Provides a deterministic context string for injecting into model prompts.
    """

    def __init__(self, config_path: str):
        self.config_path = Path(config_path)
        if not self.config_path.exists():
            raise FileNotFoundError(f"Environment config not found: {config_path}")
        with open(self.config_path) as f:
            self.config: dict = json.load(f)

        self.world_id: str = self.config["world_id"]
        self.name: str = self.config["name"]
        self.description: str = self.config["description"]
        self.physics: dict = self.config.get("physics", {})
        self.social_norms: dict = self.config.get("social_norms", {})
        self.entities: dict = self.config.get("entities", {})
        self.logic_rules: list[str] = self.config.get("logic_rules", [])
        self.forbidden_actions: list[str] = self.social_norms.get("forbidden_actions", [])

    def get_world_context(self) -> str:
        """
        Returns a deterministic natural-language description of the world
        to be injected into model system prompts.
        """
        lines = [
            f"=== WORLD: {self.name} ===",
            self.description,
            "",
            "--- PHYSICS RULES ---",
        ]
        for key, val in self.physics.items():
            if isinstance(val, dict) and "description" in val:
                lines.append(f"• {key.upper()}: {val['description']}")
            elif isinstance(val, dict):
                lines.append(f"• {key.upper()}: {json.dumps(val)}")
            else:
                lines.append(f"• {key.upper()}: {val}")

        if self.logic_rules:
            lines += ["", "--- LOGIC RULES ---"]
            for rule in self.logic_rules:
                lines.append(f"• {rule}")

        if self.forbidden_actions:
            lines += ["", "--- FORBIDDEN ACTIONS ---"]
            for action in self.forbidden_actions:
                lines.append(f"✗ {action.replace('_', ' ').title()}")

        if self.entities:
            lines += ["", "--- ENTITIES ---"]
            for entity, props in self.entities.items():
                lines.append(f"• {entity.upper()}: {json.dumps(props)}")

        return "\n".join(lines)

    def is_action_forbidden(self, action: str) -> bool:
        """Check if an action is forbidden in this world."""
        action_normalized = action.lower().replace(" ", "_")
        return action_normalized in self.forbidden_actions

    def __repr__(self):
        return f"<Environment world_id={self.world_id} rules={len(self.logic_rules)}>"
