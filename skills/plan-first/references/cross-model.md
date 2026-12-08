# Persistent independent CLI review (PlanFirst v5)

The current coding agent is the planner and orchestrator. Python is a session-aware bridge, not a second planner. By default a Codex parent calls Claude Code; a Claude Code parent calls Codex. Override using [configuration.md](configuration.md). Same-adapter review starts a fresh conversation, not a fork. No fresh reviewer session per round. The bridge sends prompts through stdin and uses CLI machine-readable output; no extra SDK or API key is required by the bridge. Provider authentication, limits and billing still apply.

## Preconditions

- Use Python 3.9+ on macOS/Linux. The selected reviewer CLI must be installed and authenticated (`claude --version`, `codex --version`). Do not install software or alter credentials automatically.
- For a Codex reviewer, have `git` on `PATH` and point `--repo` to a Git working tree. The bridge checks this during initialization.
- Confirm the selected provider(s) are approved for the actual ticket, repository, and any evidence sent to them. The `--approved` flag records that precondition; it does not grant permissions. Inspect trusted project/user hooks, plugins, MCP servers, and managed settings for unintended actions. Use only configurations approved for read-only review; do not disable mandatory policies or bypass approvals. Codex read-only sandbox does not constrain external MCP side effects. Claude restricts built-in tools to Read/Glob/Grep, denies MCP tools and requests an empty MCP configuration; managed policies may still apply. Neither is a full security boundary. Do not send secrets or restricted content. The parent must stop if these conditions cannot be met.
- The parent needs permission to run the helper and write private planning files, and the child needs its normal authentication/network/session storage. If the parent sandbox or nested-CLI guard prevents this, report it. Do not unset guards, relax sandbox, or silently substitute another mode. In a plan-only interactive mode that cannot write artifacts, use permitted planning storage or request the necessary ordinary approval; otherwise report the limitation.

## Workflow

Run the bridge at its actual installed path; do not assume `~/.agents/skills` if invoked elsewhere. All paths below are examples. Choose a **new, private directory outside the repository** per ticket/run (e.g. `$HOME/.local/state/plan-first/project-204-<unique-run-id>`). Use the same absolute `--out` path on every command. Never reuse an unrelated run, even for the same numeric issue ID. Keep parent drafts/context private as well (e.g. within a separate private temporary directory). Do not commit these artifacts by default.

Initialize once, after collecting context and drafting the initial plan in the parent conversation:

```bash
python3 "$SKILL_DIR/scripts/reconcile.py" init \
  --repo "$REPO" --ticket 'owner/repo#204' --planner codex \
  --context "$CONTEXT_FILE" --out "$RUN_DIR" --approved
```

Use `--planner claude` when the parent is Claude Code. Set max rounds from 1 to 10 as requested; default 3. Timeout defaults to 600 seconds. Omit overrides unless requested to respect config. See [configuration.md](configuration.md). Optionally supply `--planner-session-id` **only if the actual native parent session ID is known**. Never invent it. The parent does not need to launch another planner CLI.

Submit the parent-authored draft using the canonical [plan format](plan-format.md). The bridge rejects invalid headings or metadata before contacting the reviewer:

```bash
python3 "$SKILL_DIR/scripts/reconcile.py" review \
  --out "$RUN_DIR" --plan "$DRAFT_FILE"
```

Read the returned review path (JSON on stdout); inspect the findings and verify them independently in the parent. Produce the next complete draft, including ticket readiness, exact tracker action proposals and every finding disposition and its evidence, then run the same `review` command with the revised draft file. Add `--evidence "$NEW_EVIDENCE_FILE"` when important facts changed or context was compacted. Do not send the full original ticket on every pass unless needed; the first call includes it and the review session persists. Every call includes the review protocol and exact current draft. The first Claude invocation preallocates a UUID using `--session-id`, checks the returned `session_id`, then uses `--resume` for subsequent calls. The first Codex invocation extracts `thread_id` from `thread.started` JSONL; follow-ups use `codex exec ... resume <id> -`. The bridge rejects a changed ID, incomplete response, failed CLI, or invalid verdict. Never use the most-recent-session flags.

Repeat until both parent and reviewer agree on the exact current plan including ticket readiness and action proposals, a blocking decision/repeated material disagreement remains, or the configured cap is reached. The parent remains responsible for objective reconciliation and detecting scope creep; the bridge cannot verify semantic quality. If the final allowed review requests changes, report them as unresolved rather than silently changing the reviewed plan or claiming consensus.

Finalize the exact archived draft. Only if the parent independently confirms the latest `ALIGNED` review:

```bash
python3 "$SKILL_DIR/scripts/reconcile.py" finalize \
  --out "$RUN_DIR" --status ALIGNED --planner-confirmed
```

For other outcomes use `--status 'NOT ALIGNED'`, `'NEEDS DECISION'` or `'REVIEW INCOMPLETE'` and `--reason '...'`. The bridge writes `PLAN.md` with status, pass count and exact reviewed draft hash, plus `REVIEW-LOG.md` containing round hashes and reviewer outputs. It does not implement, mutate trackers or copy into the source tree. Review status is distinct from implementation readiness. Use [ticket-actions.md](ticket-actions.md) for separate, explicit authorization of selected tracker proposals. The parent can deliver it to the user's requested destination if authorized. Preserve the exact approved substantive content. Return the actual status, important decisions, limitations and plan path to the user.

## Resuming and failure handling

```bash
python3 "$SKILL_DIR/scripts/reconcile.py" status --out "$RUN_DIR"
```

`state.json` records ticket, absolute worktree, original Git HEAD/branch if available, planner/reviewer roles, fixed reviewer settings and executable path, requested model/effort, reviewer session ID, optional parent session ID, pass count, pending review and limit. Archived files include `ticket-context.md`, `plan-01.md`, `review-01.md`, and later drafts/reviews/evidence. These survive terminal closure. Resume the parent natively (`codex resume <id>` or `claude --resume <id>`) if its conversation is available; otherwise reconstruct from archived files and explicitly disclose that the planner history was reconstructed, not resumed. Tell the parent the run path, verify the stored ticket/worktree/roles, and continue the same reviewer session. Do not open the reviewer conversation concurrently elsewhere. CLI retention settings, deletion, context compaction, account changes or expired auth can affect continuity; no guarantee of perfect recall. Git HEAD/branch changes stop the run; uncommitted changes are not fingerprinted, so inspect them independently before approval.

A lock prevents simultaneous review calls. The bridge checkpoints before invoking a reviewer and does not silently start a new session on errors. After a failed or interrupted review, inspect `status`. If the previous process is no longer active, the exact same plan/evidence can be retried with `review --retry` using the saved reviewer ID. If that ID is missing or the session no longer exists, stop and mark incomplete; start a new run only with explicit user approval and report the context loss. On retry the previous turn may already have reached the provider; no exactly-once delivery is promised. A timeout is not permission to bypass a lock or resume a still-active session. A finalized run is closed. Do not edit state or archived plans/reviews manually. Keep files private (the helper uses restrictive Unix permissions); normal provider conversation storage and retention still apply.

## Official CLI documentation

- Codex non-interactive mode and JSONL/resume: https://developers.openai.com/codex/noninteractive/
- Codex CLI reference: https://developers.openai.com/codex/cli/reference/
- Claude headless JSON and session continuation: https://code.claude.com/docs/en/headless
- Claude flags: https://code.claude.com/docs/en/cli-reference

Check the installed versions when flags are rejected. Do not escalate permissions as a workaround. The bridge relies on the documented JSON result/event formats; fail closed when an installed CLI differs.

## Version boundary

Use PlanFirst v5 for new runs. Complete in-progress v2/v3/v4 runs with their corresponding prior helper, or start a new v5 run with original evidence. Do not migrate or relabel old reviews as v5 approval. A fresh review for this changed protocol is intentional, not a silent resume fallback. The plan hash covers tracker proposals only when they are in the submitted draft; the parent must verify semantic completeness.
