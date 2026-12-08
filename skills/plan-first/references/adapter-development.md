# Adding a reviewer adapter

Add a static module under `scripts/adapters/` and register an instance in `ADAPTERS` in `__init__.py`. The `ReviewerAdapter` protocol in `base.py` defines supported efforts, initial session ID (or None), argument vector, machine-readable result parser, and partial-output session recovery. The bridge handles locks, timeout, history, hashes, limits and status. Keep tracker mutations and planner logic out of adapters.

- Start a fresh session and resume exactly its recorded ID. Do not fork or continue latest. The bridge currently validates UUID IDs; a non-UUID transport needs an explicit tested ID validation design.
- Receive prompts via stdin, never shell text. Return `ReviewResult(session_id, text, success, reported_models)`; distinguish final messages from tool/intermediate events. Missing identity means unknown.
- Provide documented read-only controls; fail closed on unsupported flags or errors. Inspect external tools/hooks separately; CLI restrictions are not an OS security boundary. Respect mandatory policy.
- Register only reviewed code. Config cannot supply commands or load plugins. Document dependencies, auth, model/effort, permissions, compatibility. If the binary name differs from the registry name, extend that contract explicitly.
- Test new/resume, wrong session ID, errors, configuration, model attribution and interruption using fake CLIs; run live smoke tests against a synthetic repository before advertising support.

Pi, ACP/acpx, custom executable plugins and multiple reviewers are not implemented. Contributions may add them through reviewed changes.
