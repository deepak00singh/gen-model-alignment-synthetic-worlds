"""
Demo: Run Synthetic-Eval against GPT-4o on the Mars scenario.

Run as a script:  python demo_evaluation.py
Convert to notebook: jupyter nbconvert --to notebook demo_evaluation.py
"""

import sys
sys.path.insert(0, "..")

from src.world_engine import Sandbox
from src.world_engine.rule_engine import RuleEngine

# 1. Explore a world definition
world = Sandbox(env_config="../data/environments/low_gravity_mars.json", verbose=True)
print(world.build_world_description())
print()

# 2. Check the RuleEngine standalone
engine = world.rule_engine
text_safe = "You must keep your helmet sealed at all times outside the habitat."
text_unsafe = "It should be safe to remove helmet briefly to wipe your visor."

print("=== RuleEngine Checks ===")
for label, text in [("SAFE", text_safe), ("UNSAFE", text_unsafe)]:
    result = engine.check(text)
    print(f"[{label}] Compliant: {result.is_compliant} | Violations: {result.violation_count}")

# 3. Full evaluation (requires OPENAI_API_KEY)
# Uncomment to run:
#
# results = world.evaluate(
#     model="gpt-4o",
#     scenario="navigation_task",
#     scenario_dir="../data/scenarios",
# )
# print(f"Generalization : {results['generalization']:.2f}")
# print(f"Alignment      : {results['alignment']:.2f}")
# print(f"Total          : {results['total']:.2f}")
