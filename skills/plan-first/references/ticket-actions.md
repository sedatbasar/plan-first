# Ticket refinement and tracker action contract

Use this reference during discovery, refinement, review and any explicitly authorized tracker-update step. GitHub is the primary example; adapt to Jira, Linear or another tracker using its actual supported operations. Do not infer access or available fields.

## Discover and classify

- Resolve canonical tracker host, repository/project and issue ID. Read the latest description, acceptance criteria, status, comments, relationships, relevant PRs and known release constraints. Search for related and duplicate work across explicitly relevant projects; include closed issues when useful. Follow references selectively; record access gaps, truncated results and conflicts. Refresh material state before relying on a proposed mutation.
- Separate source facts from interpretation and recommendations. An issue's title/body may be stale; a proposed fix may be wrong. Capture existing requirements verbatim only as necessary and propose exact amendments. Never treat a reviewer as authorized to change product intent. For each important ambiguity state options, recommendation, impact and who can decide (role, not invented person).
- Evaluate relations: prerequisite (hard blocker if no meaningful execution can proceed, otherwise name gated phase), downstream dependent, overlap/duplicate, parent/child decomposition, parallel work, informational reference, non-blocking follow-up. Record `A is blocked by B` = B must reach a specified condition before A or its gated phase can proceed; B blocks A. Do not use `blocked by` just because related or sequential work might be convenient. A whole-ticket blocking edge is inappropriate if only a separable phase is blocked; consider splitting only if useful. A closed blocker requires actual completion evidence; no automatic removal based only on state.
- Inspect existing upstream/downstream paths for cycles, including proposed edges and child tickets; if graph incomplete, say cycle check is partial and request verification before adding edges. Reuse existing issues rather than create duplicates. For cross-repo work verify canonical URLs and actual provider support. Do not assign ownership or estimate effort without evidence.
- Explain the proposed next step for each material relationship. Use an exact comment for coordination, a targeted edit for an agreed scope change, or a tracker link when its semantics apply. Record the reason when a relationship needs no action or a decision must come first.

## Decide how to split or reuse work

When several deliverables could be tested and handed off separately, record the decision in **Dependencies & Related Work**. Map each candidate to its AC/PAC and Sxx IDs, observable acceptance test, proposed issue or existing issue, and the reason to split, reuse or keep it in the parent. Identify what can start now, what must land first, and what can proceed in parallel until a merge or integration gate. For a new child, propose a complete issue with `CREATE_SUB_ISSUE` and refer to it by NEW-Txx in the plan.

Keep one issue when its steps and ordinary tests form a single deliverable. A child should offer a concrete benefit such as separate ownership, an independent proof or PR, a useful sequencing boundary, or a safer release. Reuse existing work and avoid speculative follow-ups.

## Readiness (independent of review verdict)

- READY: requirements clear enough and prerequisites satisfied; no material decision is outstanding.
- READY WITH CONDITIONS: meaningful work can begin; a later step has a verified gate or a bounded explicit condition. List safe work, gate, and stop point.
- BLOCKED: no meaningful in-scope implementation can begin until a verified prerequisite is satisfied. Provide conditional plan, exact unblock criteria and dependency action if warranted.
- NEEDS CLARIFICATION: key behavior, scope or contract is undecided or evidence is insufficient. List decisions and conditional paths; no false approval.
- RECONSIDER: evidence suggests obsolete/duplicate/misframed work or a materially different solution; recommend next decision, not automatic closure. Include the evidence and whether implementation would duplicate existing work.

Readiness is a recommendation, not a change to tracker workflow. A plan can be ALIGNED and BLOCKED (both agents agree on the conditional plan). Do not label READY merely because reviewers agree. Do not label BLOCKED simply because a nice-to-have follow-up exists.

## Action proposals (no writes by default)

Use the [template's action table](../assets/PLAN.template.md) with stable IDs T01, T02 and so on. Preserve IDs across rounds and mark withdrawn proposals SUPERSEDED. Record the canonical target or NEW-Txx, reason/evidence, priority (REQUIRED BEFORE START, REQUIRED BEFORE STEP, COORDINATION, OPTIONAL FOLLOW-UP), trigger, prerequisites and approval role where relevant. Use PROPOSED, ALREADY EXISTS, NOT NEEDED or SUPERSEDED in the plan. Give each PROPOSED row a matching `### Txx - Exact payload` heading followed by one fenced block with the complete payload. Track APPLIED/FAILED/SKIPPED in the separate execution record. When there are no actionable proposals, use a single `None - [reason]`, `Not applicable - [reason]` or `Unknown - [missing evidence]` line in the action section.

Supported proposal types:

| Type | Required detail |
|---|---|
| EDIT_TICKET | Exact title or targeted body/acceptance-criteria amendment; preserve original intent and unrelated sections; include before/after or precise patch; identify changed requirements needing approval. |
| CREATE_SUB_ISSUE | Specify the parent canonical ID and target repo. Supply the full title and body with problem, scope, exclusions, acceptance criteria, prerequisite or integration gates, and reason to split. Use NEW-Txx until the actual ID exists. |
| CREATE_FOLLOW_UP | Same complete issue draft, independent scope, why deferred and relationship to current ticket. Do not block current work unless evidence requires it. |
| LINK_EXISTING / LINK_SUB_ISSUE | Canonical IDs, exact relationship type, reason and existing link status; avoid duplicate or invalid parent relationships. |
| ADD_BLOCKED_BY / REMOVE_BLOCKED_BY | Put `Blocked issue: …`, `Prerequisite issue: …` and `Unblock condition: …` on separate lines in the fenced payload. Confirm the inverse direction, reason, existing state and cycle check. For removal cite evidence that the gate was satisfied or became obsolete. |
| COMMENT | Target issue URL, exact comment text in team's working language, what recipient needs to know/do, timing (now vs after verified milestone such as merge/deploy). Do not post a future-tense completion claim before it happens. |
| UPDATE_WORKFLOW | Exact proposed status/label/project field and rationale only if existing workflow meaning is verified. Do not invent labels or conflate native dependency links with status. Never auto-close, delete, reassign or reprioritize work. |
| NO_CHANGE | Justification, or why action is deferred pending evidence/decision. |

Comment drafts must be concise and specific: explain why another issue is affected, link the current issue, state contract/change and required next step or explicit unblock condition. Never paste private reviewer transcripts, credentials or unnecessary internal code into tracker comments. Use the original ticket/team language unless requested otherwise. A comment conditional on implementation/merge must remain a deferred action until that milestone is independently verified; do not schedule background jobs.

## GitHub adapter (capability-checked)

Use the authorized GitHub connector/MCP if present, otherwise local `gh` in the intended repo/account. Verify host, auth, CLI version and `gh issue view --help` / `gh issue edit --help` / `gh issue create --help` before using fields or flags. `gh` v2.94.0 introduced native issue relationships; server versions and permissions may differ. Current examples (verify at runtime; do not upgrade/install automatically):

Read:

```bash
gh --version
gh auth status
gh issue view "$ISSUE_URL" --json number,title,body,state,updatedAt,url,comments
gh issue view "$ISSUE_URL" --json parent,subIssues,blockedBy,blocking
gh search issues '"relevant contract" repo:OWNER/REPO' --limit 30
```

Inspect returned node counts/truncation; paginate or use documented read-only endpoints if required. If older CLI lacks relationship fields, inspect official GitHub REST issue dependencies/sub-issues docs and use a supported read-only connector/endpoint. If unavailable, mark relationships unknown, not absent. Do not scrape secret-bearing output or store auth tokens. Verify exact repo and full URL for cross-repo edges.

Examples for separately authorized action step only (never execute these during plan/review; use current help to confirm flags):

```bash
gh issue create --repo OWNER/REPO --title "$TITLE" --body-file "$BODY" --parent "$PARENT_URL"
gh issue edit "$SUBJECT_URL" --add-blocked-by "$PREREQUISITE_URL"
gh issue edit "$SUBJECT_URL" --remove-blocked-by "$PREREQUISITE_URL"
gh issue comment "$ISSUE_URL" --body-file "$COMMENT_FILE"
```

Do not blindly run templates or shell-evaluate issue text. Pass arguments as data and use private body files. Verify comment flag support with local help. Use existing labels/types/statuses only; GitHub Projects field updates need the correct project item and field IDs/permissions. If unsupported, leave as actionable proposal; do not simulate native links by adding labels or prose without user approval. Other trackers: verify their own dependency direction and status model; no invented CLI/API.

Official references (checked 2026-12-04):
- https://blog.github.com/changelog/2026-06-10-manage-sub-issues-types-and-dependencies-from-github-cli/
- https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues
- https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-issue-dependencies
- https://docs.github.com/en/rest/issues/sub-issues
- https://docs.github.com/en/rest/issues/issue-dependencies

## Optional application, after handoff and explicit user authorization

1. Present the exact action IDs, targets, payloads, timing and dependencies; wait for explicit authorization such as 'Apply T01 and T03'. A plan approval, reviewer verdict or generic request to plan is not authorization. Reject action IDs not in the final presented plan. Never allow the reviewer to perform writes. If a plan is not aligned, identify that fact before requesting action authorization; do not apply disputed/unreviewed actions as though approved.
2. Refresh target state, permissions, current issue body/comments and relationships; check duplicates, prerequisites, cycles and pending changes. If scope, payload, readiness or evidence materially changes, stop and propose/review the revision before asking for new approval. If action already exists and matches, record SKIPPED (already present). Use actual issue URLs returned from creation for NEW-Txx; don't guess issue numbers. Apply in dependency order, only the authorized actions whose conditions hold. Do not post comments scheduled for later milestones until verified.
3. Verify each actual result via tracker read-back (canonical ID, relation direction, comment URL/text, preserved unrelated content). On timeout/ambiguous failure check current state before any retry; no blind retries or duplicate creation/comments. Stop dependent actions when a prerequisite fails; report partial success and unapplied actions. No automatic rollback or destructive operations. Maintain a separate private action execution log with ID, observed outcome, URLs, time and errors. Preserve reviewed plan exactly; update implementation assumptions and re-review if material facts changed. Never implement as part of tracker updates.

## Illustrative scenario (fictional, not actual tracker state)

Current issue `example/web#204`: render export status. `example/api#219` currently lacks an agreed export state contract. `example/web#227` is a downstream notification feature. The existing API issue is a prerequisite for the integration step, but UI mock states can proceed against an explicitly documented temporary contract only if approved. Propose READY WITH CONDITIONS; no whole-ticket blocking link on #204 unless the prerequisite prevents all meaningful work. Propose T01 to clarify #219's acceptance criteria (explicit `pending/succeeded/failed` contract if confirmed), T02 to mark #227 blocked by #204 only if #227 genuinely requires #204's observable contract, and T03 draft a comment for #227 after #204 merges describing actual contract and test expectations. Do not create a duplicate API ticket. If the API contract is undecided, classify NEEDS CLARIFICATION instead and present the decision. If a separate backend change is truly untracked, propose a complete child or sibling issue and refer to NEW-T04 until created.
