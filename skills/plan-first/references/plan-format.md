# PlanFirst Markdown output contract (v5)

Read [PLAN.template.md](../assets/PLAN.template.md) before creating or refining a plan. Replace all placeholders and remove illustrative rows. Use the exact English H2 headings and metadata keys from the template for every draft, even when prose is in another language. Keep each section meaningful. Use `None - [reason]`, `Not applicable - [reason]`, or `Unknown - [missing evidence]` as appropriate. Use H3/H4 for additional detail. Fence tracker payloads so their headings do not change the report structure.

## Detail levels

| Level | Choose when | Depth |
| --- | --- | --- |
| LIGHTWEIGHT | Small, well-understood bug or localized change; low uncertainty | One to three concise sentences or bullets per section where appropriate; a few concrete steps and checks. |
| STANDARD | Typical feature, bug spanning modules, or meaningful dependencies | Full template with AC IDs, evidence, action drafts, ordered steps, verification matrix and decisions. |
| DETAILED | Architecture, migration, auth/security, risky contract changes, cross-team work, or high uncertainty | Standard plus material alternatives/trade-offs, feasibility ledger, phase gates, compatibility, failure handling, rollout/rollback and ownership as relevant. |

Choose proportionately; a small task can need DETAILED if impact or uncertainty is high. User preferences override the suggested depth, not evidence, scope or review gates. Do not pad the plan with boilerplate, repeat the ticket verbatim, or artificially split routine work. Keep the output standalone for a fresh implementer: record enough context, constraints and references to carry out the approved work without the planning conversation.

## Required sections (in order)

1. **Executive Summary**: title and source, exact readiness/detail/complexity/risk metadata (see template), short rationale, executable work and gates. Complexity and risk are qualitative estimates justified by the plan; UNKNOWN is valid. Readiness is independent of review status and user authorization.
2. **Ticket Assessment**: actual problem, original requirements and acceptance criteria (AC1, AC2...), proposed criteria (PAC1...), conflicts, unknowns, decision owner when known. Keep original versus proposed changes explicit; do not assume acceptance of a new requirement.
3. **Recommended Ticket Actions**: use the action table and a `### Txx - Exact payload` heading with a fenced block for every proposed action. Use a single `None - [reason]`, `Not applicable - [reason]` or `Unknown - [missing evidence]` line when there are no actionable proposals. Use NEW-Txx for uncreated issues. Keep the complete payloads in the body submitted for review. See [ticket-actions.md](ticket-actions.md) for per-action requirements.
4. **Dependencies & Related Work**: record observed issue/PR state, date if available, canonical links, scope overlap, actual and proposed edges, direction (`A blocks B`), phase gates, parallel work, follow-ups and check limitations. For material related work, connect the relationship to the relevant Txx or explain why action is unnecessary or deferred. Use a short work breakdown when several outputs could be tested independently. Map AC/PAC and Sxx IDs to existing issues, proposed children or work kept in the parent, with a rationale and phase gates. Identify the repository revision and evidence limitations.
5. **Scope**: in scope, necessary support work, explicit exclusions, deferred follow-ups and invariants (existing behavior/contracts that must not change without approval).
6. **Technical Approach**: smallest complete solution, verified paths/symbols/versions, evidence and material alternatives. Distinguish facts, assumptions and proposed files; do not invent APIs, dependencies or command results. For material decisions give options/trade-offs, recommendation, consequence and owner. Add bounded feasibility checks where necessary.
7. **Implementation Plan**: ordered Sxx steps/phases, what/where/how, dependencies, AC/PAC coverage and observable exit gates. Show blocked steps and safe parallel work. For detailed plans include release sequencing and compatibility/rollback when applicable. Avoid writing full implementations or prescribing mechanical details without value.
8. **Verification Matrix**: AC/PAC to expected outcome, proof/test/inspection/command and current verification state. Distinguish verified existing commands from proposed ones. Include regression and end-to-end coverage where appropriate. Record what actually ran and what did not. Never assert future tests passed.
9. **Risks & Open Decisions**: evidence-based risks, mitigations, assumptions/source/fallback, missing access, unresolved decisions, owner and stop conditions.
10. **Review Summary**: cumulative stable finding IDs, disposition (ACCEPTED, PARTIALLY ACCEPTED, REJECTED, NEEDS USER DECISION), evidence and change/deferral; summarize any remaining disagreement and superseded actions. The initial draft has no findings. Do not claim the current draft was approved before review; the final bridge metadata is authoritative. A rejection requires reason and evidence, not a vote.
11. **Definition of Done**: verifiable checkboxes for criteria, necessary tests, invariant preservation and mandatory gates. Include required approved tracker actions at the appropriate trigger if needed; do not block completion on optional follow-ups. Leave unchecked until actually verified.

## Review integrity and delivery

**Choose the path before drafting.** Honor an explicit destination or private-only request. Otherwise, use the verified repository's plan convention and check that the resolved destination is inside the worktree. Look for an existing file for the same issue before choosing a new name. If there is no convention, use `docs/plans/issue-<number>-<short-title>.md` for a numbered issue or `docs/plans/<short-task-slug>.md` for free-form work. In Git projects, check whether the user can track the chosen path before describing the plan as ready to commit.

Reuse an existing plan's path when the user asked to revise it. Capture its byte-level SHA-256 before drafting and preserve any user content outside the requested edits. If intent is ambiguous or the file changed during review, surface the conflict and retain the draft privately until the user resolves it.

**Prepare one shareable body.** Use links relative to the selected destination or canonical URLs. Include only data suitable for that audience. Omit credentials. Keep restricted evidence, private paths, session identifiers and raw transcripts in permitted private storage. Use the exact complete draft with its action payloads and finding dispositions in each review round. The bridge's format checks cover sections, metadata and the action structure for new runs. The planner and reviewer assess evidence, scope, dependency correctness and readiness. Material edits, including necessary redactions after review, require reviewing the changed body again before claiming alignment.

**Deliver separately from the review archive.** For a finalized native run, export exactly one plan with its actual mode, status, completed passes and draft hash.

```bash
python3 "$SKILL_DIR/scripts/deliver.py" --destination "$PLAN_PATH" --out "$RUN_DIR"
```

The header includes supplied planner settings and explicit reviewer requests when available. It can also include model IDs the CLI reported for the latest completed pass. That usage can span multiple models. Unknown settings and unpinned CLI defaults are omitted.

For a manually managed review or when a native run failed before archiving a draft, deliver the exact best available draft with the actual status and completed pass count. Use the following command when no review pass completed.

```bash
python3 "$SKILL_DIR/scripts/deliver.py" --destination "$PLAN_PATH" --draft "$DRAFT_FILE" \
  --review-mode unreviewed --review-status 'REVIEW INCOMPLETE' --completed-passes 0
```

Use `independent-subagent`, `manual-relay` or `self-review` for those modes and label their actual outcomes. Optionally pass `--planner-model` and `--planner-effort` when known. For independent reviews, use `--reviewer-model` and `--reviewer-effort` when available from trustworthy session metadata or the user. The header labels those values as supplied. Pass `--replace-sha256` with the captured original digest only for an authorized revision. When the Python helper is unavailable, use permitted file tools to create a fresh destination with the same body and truthful review labels. For an existing destination, use a file tool that can verify the original bytes before applying the authorized revision, or surface the conflict. If the workspace cannot be written or the user requests private delivery, provide the permitted private plan path or the draft in chat and explain where it was delivered.

Keep the bridge's `PLAN.md`, `REVIEW-LOG.md`, `state.json` and numbered evidence and drafts in the private archive. Record fallback review evidence privately when available. Hand off the one delivered plan path and a brief summary of readiness, review outcome, actionable next work, blockers and proposed action IDs. Keep implementation, tracker writes and Git staging or commits outside the handoff.
