# {{Task ID or reference}} - {{Title}}

## Executive Summary

- Implementation readiness: {{READY | READY WITH CONDITIONS | BLOCKED | NEEDS CLARIFICATION | RECONSIDER}}
- Plan detail: {{LIGHTWEIGHT | STANDARD | DETAILED}}
- Complexity: {{LOW | MEDIUM | HIGH | UNKNOWN}}
- Risk level: {{LOW | MEDIUM | HIGH | UNKNOWN}}
- Source: {{ticket URL, supplied requirements, or existing plan reference}}

{{Goal, recommended outcome, readiness rationale, what can start now, and precise unblock conditions. This is a proposal, not permission to implement.}}

## Ticket Assessment

{{Summarize the actual problem, verified current behavior, clarity/feasibility, conflicting or missing requirements. For free-form work assess the request instead of inventing a ticket.}}

| ID | Original or proposed requirement | Source / evidence |
| --- | --- | --- |
| AC1 | {{Original criterion}} | {{Reference}} |
| PAC1 | {{Proposed criterion, not yet approved, if needed}} | {{Rationale}} |

## Recommended Ticket Actions

{{None - explain why, if no justified action. Otherwise use stable Txx IDs and the table below, remove unused rows.}}

| ID | Action | Target | Priority / trigger | Dependencies | Evidence / reason | Status |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | {{Action type}} | {{Canonical ID / URL or NEW-Txx}} | {{Before start / before step / after merge / follow-up}} | {{IDs or none}} | {{Evidence}} | PROPOSED |

### T01 - Exact payload

{{Full proposed issue title/body and acceptance criteria, exact ticket patch or comment, or dependency relationship and unblock criteria. Quote external payloads in fenced blocks. No action is applied by default.}}

## Dependencies & Related Work

{{Repository revision/worktree; relevant issue/PR links, current state and date if available, actual vs proposed edges, impact and ordering. Distinguish hard blockers from partial gates, parallel work and follow-ups. State missing access and duplicate/cycle-check limits.}}

## Scope

- In scope: {{Smallest complete solution, necessary supporting work and why}}
- Out of scope: {{Explicit exclusions and follow-ups}}
- Invariants: {{Existing behavior, contracts and conventions that must be preserved}}

## Technical Approach

{{Recommended approach and rationale, verified paths/symbols/patterns and versions, alternatives only when material. Distinguish proposed files from existing ones. Record feasibility evidence and any remaining bounded validation.}}

## Implementation Plan

### S01 - {{Step or phase}}

- What / where: {{Concrete behavior and verified paths/symbols or proposed files}}
- How: {{Reuse/pattern, contract and constraints}}
- Depends on: {{Earlier Sxx / actual external gate / none}}
- Covers: {{AC/PAC IDs}}
- Exit gate: {{Observable verification}}

{{Repeat for necessary steps only. A blocked phase must name its exact prerequisite.}}

## Verification Matrix

| Requirement | Expected behavior | Proof / test | State |
| --- | --- | --- | --- |
| AC1 | {{Observable outcome}} | {{Test level, path/command or proposed test; regression prevented}} | PLANNED / NOT RUN |

{{Report any checks actually performed with results separately; do not claim planned checks passed.}}

## Risks & Open Decisions

{{Material risks and mitigation, assumptions with source and fallback, decision owners, missing evidence and stop conditions. For relevant migrations add compatibility, rollout and rollback here or under Technical Approach.}}

## Review Summary

{{Before first review: No findings received yet. After each review: cumulative finding dispositions; stable IDs, evidence and resolution, unresolved disagreements, superseded actions. Do not predict or assert the verdict of the current draft. The bridge attaches authoritative final review metadata; non-CLI modes record the actual outcome honestly.}}

| Finding | Domain | Disposition | Evidence / rationale | Change or deferral |
| --- | --- | --- | --- | --- |
| {{Rxx}} | {{Domain}} | {{ACCEPTED / PARTIALLY ACCEPTED / REJECTED / NEEDS USER DECISION}} | {{Evidence}} | {{Change}} |

## Definition of Done

- [ ] {{Acceptance criteria verified with observable evidence}}
- [ ] {{Necessary regressions covered and relevant checks pass}}
- [ ] {{Invariants and explicit scope boundaries preserved}}
- [ ] {{Required gates resolved and separately authorized tracker actions handled at their stated trigger, if applicable}}

{{Do not require non-blocking follow-up work to close this ticket. Leave unverified items unchecked.}}
