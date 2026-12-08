# Design notes (PlanFirst v5)

Research checked 2026-12-04. The skill incorporates design patterns, not copied upstream code or installed external skills; it retains its existing Python bridge and no runtime third-party Python packages.

- Claudex Loop (https://github.com/chaseai-yt/claudex-loop): evidence/assumptions, observable acceptance checks, separate review trail, hash-bound approval, bounded review and distinct implementation authorization. Existing bridge already hashes drafts; v3 extends review subject to tracker recommendations and records review/plan hash in the final output and separate review log. Do not adopt implementation/commit workflow.
- Agent Review (https://github.com/IlyaSemenov/agent-review-skill): top-down intent/solution/implementation review, manual relay fallback with round identifier, avoid pointless iterations, explicit dispositions and coverage limitations. Keep parent in charge and persistent session; no extra Node runtime.
- Cross Review (https://cross-review.tlelabs.com/docs/skills/loop-plan/ and https://cross-review.tlelabs.com/docs/start/concepts/): invariants, feasibility evidence, binary acceptance/proof gates, phase dependencies, distinguish stalled debate from agreement. Do not add dashboard, MCP runner or automatic spike writes.
- Claude Consensus (https://github.com/ehwjh2010/claude-consensus/blob/master/SKILL.md): isolate reviewer context per requirement and expose blocked consensus. Keep existing parent as planner instead of introducing a consensus subagent.

Novel v3 layer: ticket-level review, separate implementation readiness, evidence-based issue decomposition/dependency graph, reviewed exact action proposals and explicit opt-in application. These are procedural instructions executed by the host's authorized tracker tools; the Python bridge does not mutate a tracker. No claim of live provider or tracker verification from the package tests.

V4 adds a native adapter registry, strict configuration, same-adapter fresh sessions, model/effort overrides and honest model identity reporting. No extra runtime dependency or arbitrary executable loading. Pi, ACP and multi-reviewer scheduling remain out of scope.

V5 renames the skill to PlanFirst, adds a shared Markdown output contract and template with three detail levels, and makes PLAN.md and REVIEW-LOG.md the final artifacts. A structural check runs before reviewer calls and at finalization; it is not a semantic approval gate. State version changes intentionally to prevent treating a prior-format review as new-format approval.
