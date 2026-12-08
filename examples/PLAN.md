# #204 - Display export status

## Executive Summary

- Implementation readiness: READY WITH CONDITIONS
- Plan detail: STANDARD
- Complexity: MEDIUM
- Risk level: MEDIUM
- Source: Synthetic example, `example/web#204` (not a real issue).

Display the export lifecycle and preserve downloads. The status component can be built and tested using fixture states while the existing API ticket defines the backend contract. The integration child waits for both. This is an illustrative, unreviewed draft.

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
| T01 | EDIT_TICKET | example/web#204 | COORDINATION after product approval | Approval of PAC1 | Keep the retry decision explicit | PROPOSED |
| T02 | CREATE_SUB_ISSUE | NEW-T02 | COORDINATION before assigning component work | None | The component can be implemented and tested without the API | PROPOSED |
| T03 | CREATE_SUB_ISSUE | NEW-T03 | COORDINATION before assigning integration work | NEW-T02 and example/api#219 gate integration | The status integration has its own contract and regression checks | PROPOSED |
| T04 | COMMENT | example/web#227 | OPTIONAL FOLLOW-UP after #204 merge | S03 and verified merge | Notify the downstream team if it still needs the contract | PROPOSED |

### T01 - Exact payload

```text
Append to the existing acceptance criteria of example/web#204:
- [ ] When a retry starts, the export status returns to pending. Completion from a previous attempt leaves the current status alone.
```

### T02 - Exact payload

```text
Repository: example/web
Parent issue: example/web#204
Title: Build the accessible export status component
Body:
Export users need to understand the current state. Build a component that accepts status as an input and renders it with accessible text. Keep API wiring and retries in the integration child.

Acceptance criteria:
- [ ] Component tests render pending, succeeded and failed using fixtures and verify accessible labels.
- [ ] The component can be integrated through its status input without changing the existing download controls.

This work can start without the backend and has a separate component-level proof.
```

### T03 - Exact payload

```text
Repository: example/web
Parent issue: example/web#204
Title: Connect export status to the backend contract
Body:
Connect the component from NEW-T02 to the status contract from example/api#219. Use the current download flow. Keep API redesign and downstream notifications outside this change. Apply the retry criterion only if approved in #204.

Acceptance criteria:
- [ ] An integration test shows pending, succeeded and failed using backend responses.
- [ ] A download succeeds through the current flow without changing its behavior.
- [ ] If the retry criterion is approved, prove that a stale completion leaves the current attempt's status alone.

Verify the API values and the component’s input before integrating. This child can be verified with an integration test independently of downstream work.
```

### T04 - Exact payload

```text
The export status contract now distinguishes pending, succeeded, and failed. Please verify notification integration against the finalized retry behavior from #204 before implementation.
```

## Dependencies & Related Work

| Work package | Criteria and steps | Issue decision and gates |
| --- | --- | --- |
| Status component | AC1, S01 | Split into NEW-T02. A component test with fixture statuses verifies the isolated deliverable; work can start while the backend is being defined. |
| Backend status contract | AC1, S02 prerequisite | Reuse example/api#219. Confirm the issue covers the required status values and attempt identity. Its contract gates S02 integration, while S01 and integration test preparation can start. |
| API integration | AC1, AC2 and PAC1 if approved, S02 | Split into NEW-T03. The integration test covers wiring and download compatibility. Prepare tests in parallel, then integrate after NEW-T02 and the checked backend contract. |
| Final acceptance | AC1, AC2 and PAC1 if approved, S03 | Keep in example/web#204. The parent confirms the combined outcome and the scope decision for PAC1. |

The backend condition gates a phase of #204. Record it in the plan without a whole-ticket tracker edge. Downstream example/web#227 can be coordinated through T04 if the need remains after merge. These are synthetic relationships. Verify actual issue state and duplication before applying any approved action.

## Scope

- In scope: status rendering, approved retry semantics, accessibility and regression coverage.
- Out of scope: API redesign, notification redesign, unrelated refactors and dependency upgrades.
- Invariants: existing download flow and API contract remain compatible.

## Technical Approach

Reuse existing export status components and state mechanisms if confirmed in the repository. Do not add a new state library just for this feature. Verify the backend status values, attempt identity and error mapping against the actual code and pinned dependencies. No file paths are claimed because the example has no real repository. Resolve this evidence gap before implementation.

## Implementation Plan

### S01 - Build and verify the status component

- Where/how: locate actual export status components and existing accessibility conventions; confirm paths before coding.
- Depends on: None. Use fixture status values until the backend is available.
- Covers: AC1 component behavior.
- Exit gate: component tests verify accessible text for all three states.

### S02 - Integrate backend contract

- Where/how: verify the API contract and connect the S01 component using the current state mapping.
- Depends on: S01 and verified contract from example/api#219.
- Covers: AC1 and AC2, plus PAC1 if approved.
- Exit gate: integration tests show correct state transitions and preserve downloads. If approved, prove stale completion leaves the current retry state alone.

### S03 - Verify and hand off

- Where/how: use actual repository regression and accessibility test commands, once verified.
- Depends on: S01 and S02.
- Covers: AC1, AC2, PAC1 if approved.
- Exit gate: download regression and status behavior pass. T04 can be considered separately after merge.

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
