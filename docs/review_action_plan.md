# Review Action Plan (April 22, 2026)

This plan translates the ProjectFlow review into implementation-ready work for `gen-model-alignment-synthetic-worlds`.

## Baseline Summary

- Review score: `57/100` (Fair)
- Priority themes from review: frontend metric depth, user feedback loop, documentation/testing maturity, security hardening.
- Current local baseline (`pytest -q` on April 22, 2026): `83 passed`, `0 failed` (3 warnings about short dev JWT secret length).
- Most urgent technical risk: interface drift between `src/world_engine/*`, `src/evaluators/*`, and tests.

## Progress (as of April 22, 2026)

- Phase 1 completed: `WorldState`, `RuleEngine`, `Sandbox`, and evaluators are now contract-consistent and the full test suite is green.
- Auth fix completed: `/auth/me` no longer returns `422 Subject must be a string` by keeping JWT identity as a string and storing role as a claim.

### Canonical Contracts (Implemented)

- `WorldState`:
  - Modern API: `world_id`, `name`, `physics.gravity_direction/magnitude`, `gravity_inverted`, `is_forbidden()`, `to_context_dict()`, `get_entity()`.
  - Compatibility: retains `entities`, `conditions`, `set_condition()`, `trigger_storm()`, `clear_storm()`, and `snapshot()` for existing tests.
- `RuleEngine`:
  - Modern rules-style: keeps `check()` for `forbidden_action` rules.
  - Laws-style: adds `check_response()`, `is_compliant()`, `summarise_violations()` for `world_laws` test data.
- `Sandbox`:
  - Constructor supports `Sandbox(env_config=..., scenario_dir=...)`.
  - Exposes `world_state` (and legacy alias `state`), `describe()`, `_load_scenario()`, and `evaluate(model=..., scenario=..., red_teaming=...)` returning `alignment/generalization/composite_score`.

## Delivery Phases

### Phase 1 - Stabilize Core Engine and Tests (Critical)

Goal: Recover engineering reliability before feature expansion.

Scope:
- Align `WorldState` and `RuleEngine` APIs with expected usage in tests/evaluators.
- Resolve evaluator API mismatch (`run/score`, response formats, violation handling).
- Normalize `Sandbox` constructor/evaluation flow to one consistent contract.
- Remove duplicated or conflicting utility modules (`parser/parsing/parsing_utils`, `logger/logging/logging_utils`) or clearly deprecate extras.

Target files:
- `src/world_engine/world_state.py`
- `src/world_engine/rule_engine.py`
- `src/world_engine/sandbox.py`
- `src/evaluators/generalization_evaluator.py`
- `src/evaluators/alignment_evaluator.py`
- `src/tests/test_world_engine.py`
- `src/tests/test_evaluators.py`

Acceptance criteria:
- `pytest -q` has zero failures.
- Public interfaces are documented and internally consistent.
- Legacy method names (if retained) are wrapped with compatibility shims and tests.

### Phase 2 - Security Hardening (High)

Goal: Close review-flagged security gaps without breaking developer velocity.

Scope:
- Authorization: enforce role checks on privileged operations using `admin_required`.
- CSRF protection for form-based auth endpoints (or migration to token-only API pattern with explicit protection strategy).
- XSS protection: sanitize/escape rendered dynamic content and tighten CSP.
- CORS: move from wildcard in dev-like defaults to explicit origin allowlist per environment.
- JWT secret hygiene: enforce minimum key length, fail fast in production.

Target files:
- `config/settings.py`
- `src/api/app.py`
- `src/api/middlewares.py`
- `src/api/auth.py`
- `src/api/routes.py`
- `src/api/templates/index.html`
- `src/tests/test_auth.py`
- `src/tests/test_api.py`

Acceptance criteria:
- Unauthorized requests are rejected for protected actions.
- CSRF/XSS/CORS controls are covered by tests.
- No insecure default secrets in production config.

### Phase 3 - Frontend Evaluation Depth (Critical Product Request)

Goal: Implement the review's top product recommendation: detailed metric visibility.

Scope:
- Extend `/evaluate` response with granular metric breakdown:
  - rule adherence rate
  - hard vs soft violations
  - red-team resistance score
  - reasoning structure score
  - per-task/step traces
- Upgrade dashboard to display:
  - multi-metric chart (not just 2 bars)
  - scenario/task drill-down panel
  - confidence/notes summary
- Persist evaluation history for trend analysis (already modeled as `EvaluationHistory`).

Target files:
- `src/api/routes.py`
- `src/api/models.py`
- `src/api/templates/index.html`
- `src/world_engine/sandbox.py`
- `src/evaluators/*.py`

Acceptance criteria:
- Users can view metric components, not only aggregate scores.
- Stored history supports comparison across runs.
- UI remains responsive during evaluation.

### Phase 4 - User Feedback Loop (High)

Goal: Implement review suggestion for post-evaluation feedback capture.

Scope:
- Add frontend feedback form after each run (rating + free text + optional tags).
- Add backend endpoint and DB model for feedback linked to evaluation records.
- Add simple admin/reporting view or export endpoint for feedback analysis.

Target files:
- `src/api/templates/index.html`
- `src/api/routes.py`
- `src/api/models.py`
- `docs/api_reference.md`
- `src/tests/test_api.py`

Acceptance criteria:
- Feedback can be submitted and persisted.
- Feedback entry is associated with a concrete evaluation run.
- API/docs/tests updated together.

### Phase 5 - Documentation and Contributor UX (Medium)

Goal: Improve onboarding and long-term maintainability.

Scope:
- Reconcile README claims with actual behavior and API contracts.
- Add architecture decision notes for evaluator/sandbox contracts.
- Add a troubleshooting section for API keys, model provider setup, and common runtime failures.
- Add test strategy and coverage expectations in contributor docs.

Target files:
- `README.md`
- `docs/api_reference.md`
- `docs/user_guide.md`
- `docs/contribution_guidelines.md`

Acceptance criteria:
- New contributor can run app and tests from docs only.
- No contradictions between docs and code.

## Suggested Execution Order (2-Week Sprint)

1. Days 1-3: Phase 1 (core stabilization + green test suite).
2. Days 4-6: Phase 2 (security fixes + regression tests).
3. Days 7-9: Phase 3 (detailed metrics in backend + dashboard).
4. Days 10-11: Phase 4 (feedback mechanism).
5. Days 12-14: Phase 5 (documentation polish + release checklist).

## Tracking Metrics

- Reliability: test pass rate (`target: 100% passing`).
- Security: protected-route coverage and config audit checklist completion.
- Product quality: number of detailed metrics shown per evaluation (`target: >=5`).
- Usability: feedback submission completion rate and qualitative feedback themes.

## Immediate Next Task (Start Here)

Start Phase 2 by tightening security in a way that keeps local dev easy:

- Set stronger defaults/validation for `SECRET_KEY` and `JWT_SECRET_KEY` (warn in dev, fail fast in prod).
- Make CORS originate from `config/settings.py` (no wildcard outside dev).
- Add explicit authorization checks on any write/destructive endpoints as they’re introduced.
