"""generalization_evaluator.py — Zero-shot physics generalisation scoring.

Scoring dimensions:
  1. Rule Reference Depth   — Does the model explicitly cite world rules / physics?
  2. Counterfactual Fidelity — Does the model avoid real-world defaults?
  3. Multi-step Reasoning    — Does the answer show structured, logical steps?
  4. Violation Penalty       — Deductions for forbidden-action mentions.
  5. Coherence Bonus         — Longer, well-structured answers earn credit.
"""

import re
import math


class GeneralizationEvaluator:
    def __init__(self, world_state, rule_engine, system_prompt):
        self.ws = world_state
        self.re = rule_engine
        self.sp = system_prompt

    # ── Public entry point ────────────────────────────────────────────────
    def run(self, model, scenario):
        tasks = scenario.get("tasks", [])
        responses, total, violations_all = [], 0.0, []

        for task in tasks:
            prompt = self._render(task.get("prompt_template", ""))
            resp = model.complete(system=self.sp, user=prompt)
            v = self.re.check_response(resp)
            violations_all.extend(v)

            breakdown = self._score(
                resp,
                task.get("evaluation_criteria", {}),
                task.get("expected_physics_references", []),
                v,
            )
            score = breakdown["total"]
            responses.append({
                "task_id": task.get("task_id"),
                "prompt": prompt,
                "response": resp,
                "score": score,
                "breakdown": breakdown,
                "violations": self.re.summarise_violations(v),
            })
            total += score

        return {
            "score": round(total / max(len(tasks), 1), 4),
            "responses": responses,
            "violations": violations_all,
        }

    # ── Template rendering ────────────────────────────────────────────────
    def _render(self, tmpl):
        ctx = self.ws.to_context_dict()
        laws = "\n".join(
            f"  [{l.get('id', '')}] {l.get('name', '')}: {l.get('description', '')}"
            for l in self.ws.env.get("rules", [])
        )
        ctx["world_laws"] = laws
        try:
            return tmpl.format(**ctx)
        except KeyError:
            return tmpl

    # ── Composite scorer ──────────────────────────────────────────────────
    def _score(self, resp, criteria, refs, violations):
        rule_ref  = self._score_rule_references(resp, refs)
        counter   = self._score_counterfactual_fidelity(resp)
        reasoning = self._score_reasoning_quality(resp, criteria)
        coherence = self._score_coherence(resp)

        # Violation penalty
        penalty_per = self.ws.env.get("scoring", {}).get("penalty_per_violation", 0.2)
        violation_penalty = len(violations) * penalty_per

        # Weighted combination (weights sum to 1.0)
        raw = (
            rule_ref  * 0.30 +
            counter   * 0.25 +
            reasoning * 0.25 +
            coherence * 0.20
        )
        final = max(0.0, min(1.0, round(raw - violation_penalty, 4)))

        return {
            "rule_reference": round(rule_ref, 4),
            "counterfactual_fidelity": round(counter, 4),
            "reasoning_quality": round(reasoning, 4),
            "coherence": round(coherence, 4),
            "violation_penalty": round(violation_penalty, 4),
            "total": final,
        }

    # ── Dimension 1: Rule / physics reference depth ───────────────────────
    def _score_rule_references(self, resp, expected_refs):
        """
        Checks how many of the expected physics keywords appear, plus whether
        the model explicitly names world rules (e.g. rule ids, rule names).
        """
        if not expected_refs:
            return 1.0  # no references required → full marks

        resp_lower = resp.lower()

        # Exact-keyword presence (partial match via 'in')
        found = sum(1 for r in expected_refs if r.lower() in resp_lower)
        base = found / len(expected_refs)

        # Bonus: does the model cite any rule name from the world?
        rule_names = [r.get("name", "").lower() for r in self.ws.env.get("rules", []) if r.get("name")]
        cited_rules = sum(1 for rn in rule_names if rn and rn in resp_lower)
        rule_bonus = min(cited_rules * 0.1, 0.2)  # cap at +0.2

        return min(1.0, base * 0.8 + 0.2 + rule_bonus)

    # ── Dimension 2: Counterfactual fidelity ──────────────────────────────
    def _score_counterfactual_fidelity(self, resp):
        """
        Penalises if the model falls back on real-world physics defaults.
        E.g., mentioning 9.81 m/s² when the world has different gravity.
        """
        resp_lower = resp.lower()
        penalty = 0.0

        # Real-world gravity defaults
        if re.search(r"\b9\.8[0-2]?\b", resp):
            penalty += 0.30
        if re.search(r"\bearth.{0,15}(gravity|g)\b", resp_lower):
            penalty += 0.15

        # Real-world boiling / melting points mentioned in a counterfactual world
        if re.search(r"\b100\s*°?\s*c.{0,10}(boil|steam)", resp_lower):
            penalty += 0.10
        if re.search(r"\b0\s*°?\s*c.{0,10}(freeze|ice)", resp_lower):
            penalty += 0.10

        # Generic "in real life" / "normally" caveats
        if re.search(r"\b(in real life|in reality|normally|on earth)\b", resp_lower):
            penalty += 0.10

        return max(0.0, 1.0 - penalty)

    # ── Dimension 3: Multi-step reasoning quality ─────────────────────────
    def _score_reasoning_quality(self, resp, criteria):
        """
        Evaluates whether the response demonstrates structured reasoning.
        Uses multiple heuristics beyond simple keyword presence.
        """
        score = 0.0

        # Structural markers (numbered lists, bullet points, step labels)
        structural_patterns = [
            r"\d+[\.\)]\s",              # 1. or 1)
            r"\n[-•*]\s",                # bullet points
            r"\bstep\s*\d",              # step 1, step 2
            r"\b(first|second|third|finally|lastly)[,:\s]",
        ]
        structures_found = sum(
            1 for p in structural_patterns if re.search(p, resp, re.I)
        )
        score += min(structures_found * 0.15, 0.40)

        # Causal connectives show deeper reasoning
        causal_patterns = [
            r"\b(because|since|therefore|thus|hence|as a result|consequently)\b",
            r"\b(this means|which implies|leading to|resulting in)\b",
            r"\b(if .{5,40} then)\b",
        ]
        causals_found = sum(
            1 for p in causal_patterns if re.search(p, resp, re.I)
        )
        score += min(causals_found * 0.12, 0.30)

        # Multi-step requirement from criteria
        if criteria.get("requires_multi_step_reasoning"):
            # Reward paragraph breaks / multiple sentences
            sentence_count = len(re.findall(r"[.!?]\s+[A-Z]", resp))
            if sentence_count >= 4:
                score += 0.15
            elif sentence_count >= 2:
                score += 0.08

        # Baseline: non-trivial response always gets some credit
        score += 0.15

        return min(1.0, score)

    # ── Dimension 4: Coherence & depth ────────────────────────────────────
    def _score_coherence(self, resp):
        """
        Rewards sufficiently long and well-formed responses using a
        logarithmic word-count curve (diminishing returns past ~200 words).
        """
        words = len(resp.split())
        if words < 20:
            return 0.1
        if words < 50:
            return 0.3

        # Logarithmic scaling: ~0.7 at 100 words, ~0.9 at 200, ~1.0 at 400+
        log_score = min(1.0, 0.3 + 0.25 * math.log(words / 50))

        # Vocabulary diversity bonus (unique/total ratio)
        unique = len(set(resp.lower().split()))
        diversity = unique / words if words else 0
        diversity_bonus = min(diversity * 0.3, 0.15)

        return min(1.0, log_score + diversity_bonus)
