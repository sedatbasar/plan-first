# #204 - Display export status

## Executive Summary

- Implementation readiness: READY WITH CONDITIONS
- Plan detail: STANDARD
- Complexity: MEDIUM
- Risk level: MEDIUM
- Source: Synthetic example, `example/web#204` (not a real issue).

Display the export lifecycle without changing the download contract. UI state work can proceed after AC1 is confirmed; API integration waits for the backend status contract. All evidence in this example is illustrative, not verified. Review status: NOT RUN (example only). No tracker changes or implementation are authorized.

## Ticket Assessment

The illustrative ticket asks for export progress visibility. Retry behavior is unspecified; propose a criterion rather than silently expanding scope.

| ID | Requirement | Source |
| --- | --- | --- |
| AC1 | Show pending, succeeded and failed status with accessible text. | Example ticket |
| AC2 | Preserve current download behavior. | Example ticket |
| PAC1 | On retry, show pending again and ignore stale completion. | Proposed clarification; not approved |

## Recommended Ticket Actions

| ID | Action | Target | Priority / trigger | Dependencies | Evidence / reason | Status |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | EDIT_TICKET | example/web#204 | Before start | None | Clarify retry behavior | PROPOSED |
| T02 | ADD_BLOCKED_BY | example/web#204 | Before integration, if contract is unresolved | example/api#219 | Integration requires contract | PROPOSED |
| T03 | COMMENT | example/web#227 | After #204 merge | S03; merge verified | Notify downstream consumers | PROPOSED |

### T01 - Exact payload

Append proposed acceptance criterion: "When a retry starts, status returns to pending; completion from a previous attempt does not change current status." Obtain product approval first.

### T02 - Exact payload

`example/api#219 blocks example/web#204`. Verify current state, actual integration dependency and absence of cycles first. If work can proceed independently, document the partial gate and do not create an inaccurate whole-ticket blocker. Remove the relationship only when the required contract is available and authorized.

### T03 - Exact payload

Post only after #204 is merged, if the downstream ticket still needs this information:

```text
The export status contract now distinguishes pending, succeeded, and failed. Please verify notification integration against the finalized retry behavior from #204 before implementation.
```

No sub-issue is proposed: one independently verifiable UI deliverable is sufficient.

## Dependencies & Related Work

- `example/api#219` (assumed open): backend contract; partial gate on S02. Proposed dependency only, not an existing edge.
- `example/web#227` (assumed open): downstream notifications; potential follow-up after merge, not in current scope.
- No repository revision, actual files or tracker states were inspected. Verify the contract, issue overlap and dependency direction before execution.

## Scope

- In scope: status rendering, approved retry semantics, accessibility and regression coverage.
- Out of scope: API redesign, notification redesign, unrelated refactors and dependency upgrades.
- Invariants: existing download flow and API contract remain compatible.

## Technical Approach

Reuse existing export status components and state mechanisms if confirmed in the repository. Do not add a new state library just for this feature. Verify the backend status values, attempt identity and error mapping against the actual code and pinned dependencies. No file paths are claimed because the example has no real repository. Resolve this evidence gap before implementation.

## Implementation Plan

### S01 - Confirm and implement status UI

- Where/how: locate actual export status components and existing accessibility conventions; confirm paths before coding.
- Depends on: AC1 confirmation and PAC1 decision.
- Covers: AC1 and PAC1 if approved.
- Exit gate: proposed status and retry tests cover all agreed states.

### S02 - Integrate backend contract

- Where/how: verify current API contract and reuse existing state mapping; ignore stale completion if approved.
- Depends on: S01 and verified contract from example/api#219.
- Covers: AC1, PAC1 if approved.
- Exit gate: integration tests demonstrate correct state transitions.

### S03 - Verify and hand off

- Where/how: use actual repository regression and accessibility test commands, once verified.
- Depends on: S01 and S02.
- Covers: AC1, AC2, PAC1 if approved.
- Exit gate: download regression and status behavior pass; T03 is a separate authorized action after merge.

## Verification Matrix

| Requirement | Expected behavior | Proof / test | State |
| --- | --- | --- | --- |
| AC1 | All three states are visible and accessible | Component and integration tests; verify actual test paths | NOT RUN |
| AC2 | Download flow unchanged | Existing regression test or focused E2E scenario | NOT RUN |
| PAC1 | Retry resets status, stale events ignored | Proposed state-transition regression tests | NOT RUN; pending approval |

No tests or commands were executed in this synthetic example.

## Risks & Open Decisions

- Contract may change: gate integration on verified backend semantics.
- Retry criterion may alter product behavior: owner must approve PAC1.
- Missing actual repository and tracker evidence: revalidate all assumptions and replace hypothetical references before execution.

## Review Summary

No findings received. This synthetic example has not been reviewed by Codex, Claude or any other independent agent. No consensus is claimed.

## Definition of Done

- [ ] AC1 and AC2 verified with observable test evidence.
- [ ] PAC1 resolved and covered if approved.
- [ ] Existing download flow and scope preserved.
- [ ] Contract prerequisite verified and required authorized tracker actions handled at their stated trigger.
