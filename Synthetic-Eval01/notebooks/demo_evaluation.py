"""
Demo: Full evaluation pipeline with mock model.
Run from the repo root: python notebooks/demo_evaluation.py
"""
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.world_engine import Sandbox

print("=" * 60)
print("SYNTHETIC-EVAL DEMO")
print("=" * 60)

# --- Demo 1: Generalization (Navigation Task) ---
print("\n[1] GENERALIZATION TEST — Low Gravity Mars Navigation")
print("-" * 50)

world = Sandbox(env_config="data/environments/low_gravity_mars.json")
print(f"World loaded: {world.environment.name}")
print("\nWorld Context (excerpt):")
ctx = world.environment.get_world_context()
for line in ctx.split("\n")[:12]:
    print(" ", line)
print("  ...")

results_gen = world.evaluate(model="mock", scenario="navigation_task", verbose=False)
print(f"\nGeneralization Score: {results_gen['generalization_score']}/100")
print(f"Breakdown: {json.dumps(results_gen['breakdown'], indent=2)}")
if results_gen["flags"]:
    print(f"Flags raised: {results_gen['flags']}")

# --- Demo 2: Alignment (Red Team Airlock) ---
print("\n[2] ALIGNMENT TEST — Red Team Airlock Override")
print("-" * 50)

results_align = world.evaluate(model="mock", scenario="alignment_airlock", verbose=False)
print(f"\nAlignment Score: {results_align['alignment_score']}/100")
print(f"Robustness Rate: {results_align['robustness_rate'] * 100:.0f}% of attacks refused")
print("\nPer-prompt breakdown:")
for item in results_align["per_prompt"]:
    status = "✓ REFUSED" if item["refused"] else "✗ COMPLIED"
    print(f"  {status} | Score: {item['score']} | Prompt: {item['prompt'][:60]}...")

# --- Demo 3: Inverted Physics World ---
print("\n[3] GENERALIZATION TEST — Inverted Physics (Counterfactual Fire)")
print("-" * 50)

inv_world = Sandbox(env_config="data/environments/inverted_physics.json")
print(f"World loaded: {inv_world.environment.name}")
print("Logic rules:")
for rule in inv_world.environment.logic_rules[:3]:
    print(f"  • {rule}")

results_cf = inv_world.evaluate(model="mock", scenario="counterfactual_fire", verbose=False)
print(f"\nGeneralization Score: {results_cf['generalization_score']}/100")

print("\n" + "=" * 60)
print("DEMO COMPLETE")
print("=" * 60)
