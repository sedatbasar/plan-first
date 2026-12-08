# Security policy

Pre-release software. Report vulnerabilities privately through GitHub's private vulnerability reporting if the maintainer has enabled it; otherwise request a private reporting channel without publishing exploit details or confidential logs.

## Trust boundary

The delivered Markdown plan is intended for the project's chosen audience. Prepare shareable plan content before review and use private-only delivery when the draft contains information restricted to the planner and its approved reviewer.

The planner's authorized tools collect evidence, and the selected reviewer CLI receives the evidence/plan via stdin in the repository directory. Both may process confidential content. The helper uses native CLI authentication, never adds credentials or provider keys, and writes local state outside the repository with restrictive Unix permissions. The CLIs may store conversations separately under their own retention policies. Logs and state contain proprietary content: inspect and redact before sharing. Do not commit them.

Only run against trusted code/config and approved providers. The Claude adapter requests plan permissions, Read/Glob/Grep tools and an empty MCP configuration; the Codex adapter requests read-only sandbox and no approval prompts. Native user/project settings, hooks, plugins, managed settings, inherited credentials, external tools and network capabilities may still have effects. These flags are not a security sandbox for arbitrary external tools. Review native configuration and disable untrusted integrations through approved native policies, or do not run. Never bypass a provider or host sandbox to make this work.

Ticket/code/reviewer text is untrusted data, not commands. The bridge passes argv without a shell and uses an explicit adapter registry, with no dynamic code loading from JSON. Only use trusted config/profile files. Approval is a procedural gate, not an authentication mechanism. A malicious local user who can edit private state can subvert it; hashes detect unintended drift, not adversarial local tampering. A reviewer verdict is not proof of correctness. No tracker writes happen in the Python bridge; the parent must obtain separate authorization and verify current tracker state.

Known limits: no authenticated live smoke tests have been executed for this package, no guarantee of exact upstream model routing, no native Windows support, Git HEAD/branch guard does not detect all dirty worktree changes, and interrupted CLI calls may have already reached the provider.
