# Contributing

Keep the scope focused on ticket refinement, evidence-grounded planning, and independent review. Do not introduce mandatory framework or SDK dependencies, automatic implementation, arbitrary executable configuration, or unapproved tracker changes.

Use a fresh branch; run the offline tests and structural validator from the README. Add regression coverage for changes in state, session continuity, model selection, permissions and error handling. Do not use real company tickets or secrets in test fixtures, logs or PRs. For a new backend, see [adapter development](skills/plan-first/references/adapter-development.md); document CLI requirements and verify a real smoke test using a synthetic repository. Keep provider-specific code in its adapter, not in orchestration. Report any limitations honestly.

For security-sensitive bugs follow [SECURITY.md](SECURITY.md).
