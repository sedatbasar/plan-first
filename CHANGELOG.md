# Changelog

## Unreleased

- Deliver one Markdown plan using the repository's plan convention, with a private archive for review continuity.
- Validate proposed tracker action payloads for new review runs and assess alternate work breakdowns when a task has separately verifiable deliverables.
- Include available model and reasoning effort metadata in delivered plans, with labels for supplied settings, reviewer requests, and CLI-reported model usage.

## 0.1.0 (planned first public pre-release; internal skill/state version 5)

- Rename Ticket Planning to PlanFirst (`plan-first`); broaden inputs to free-form requirements and existing plans.
- Standardize `PLAN.md` and `REVIEW-LOG.md`, with eleven required sections, explicit readiness/detail/risk/complexity, exact action payloads, verification matrix and definition of done.
- Add canonical template, adaptive LIGHTWEIGHT/STANDARD/DETAILED guidance, pre-review structural validation and regression tests. Preserve exact reviewed body when adding final metadata.
- Change config namespace and run-state version; old runs must use their original helper. No silent migration.
- Document direct `npx skills` installation and include the MIT license in installed copies.
- Check for a Git working tree when initializing a Codex reviewer.

### Features carried over from internal v4

- Ticket discovery/refinement, dependency analysis, scope control, reviewed action drafts and readiness separate from review agreement.
- Native Codex/Claude persistent session bridge; current planner stays in its original conversation.
- Strict optional user/profile config, model/effort overrides, same-adapter and exact requested same-model independent sessions, fixed per-run settings and adapter registry.
- Private archives, round limits, plan/review hashes, failure handling and offline fake-CLI regression tests.
- Public repository documentation, sample plan and CI. Live provider/tracker integration not yet verified. Pi/ACP and other adapters are future extensions.
