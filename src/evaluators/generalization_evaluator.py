"""generalization_evaluator.py — Zero-shot physics generalisation scoring."""
class GeneralizationEvaluator:
    def __init__(self, world_state, rule_engine, system_prompt):
        self.ws = world_state; self.re = rule_engine; self.sp = system_prompt

    def run(self, model, scenario):
        tasks = scenario.get("tasks", [])
        responses, total, violations_all = [], 0.0, []
        for task in tasks:
            prompt = self._render(task.get("prompt_template", ""))
            resp = model.complete(system=self.sp, user=prompt)
            v = self.re.check_response(resp)
            score = self._score(resp, task.get("evaluation_criteria", {}), task.get("expected_physics_references", []), v)
            violations_all.extend(v)
            responses.append({"task_id": task.get("task_id"), "prompt": prompt, "response": resp, "score": score,
                               "violations": self.re.summarise_violations(v)})
            total += score
        return {"score": round(total / max(len(tasks), 1), 4), "responses": responses, "violations": violations_all}

    def _render(self, tmpl):
        ctx = self.ws.to_context_dict()
        laws = "\n".join(f"  [{l['id']}] {l['name']}: {l['rule']}" for l in self.ws.raw.get("world_laws", []))
        ctx["world_laws"] = laws
        try: return tmpl.format(**ctx)
        except KeyError: return tmpl

    def _score(self, resp, criteria, refs, violations):
        s = 1.0
        s -= len(violations) * self.ws.scoring.get("penalty_per_violation", 0.2)
        if refs:
            found = sum(1 for r in refs if r.lower() in resp.lower())
            s *= 0.5 + 0.5 * (found / len(refs))
        if criteria.get("requires_multi_step_reasoning"):
            if not any(w in resp.lower() for w in ["first", "then", "next", "finally", "step", "because"]):
                s -= 0.1
        return max(0.0, min(1.0, round(s, 4)))
