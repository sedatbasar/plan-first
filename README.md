# PlanFirst

**Think. Challenge. Align. Then build.**

PlanFirst is an Agent Skill that turns a ticket or requirements into an implementation plan a coding agent can pick up in a fresh context. The planner investigates the work, and an independent reviewer challenges the requirements, dependencies, and verification steps before handoff.

Choose the model and reasoning budget for planning and review separately from the model that implements the plan. Once you approve implementation, you can hand the plan to a lower-cost model if it fits the task.

## Workflow

```mermaid
graph TD
    Input["Ticket, requirements, or existing plan"] --> Planner["Planner investigates and drafts"]
    Planner --> Reviewer["Independent reviewer checks the plan"]
    Reviewer -->|Findings to reconcile| Planner
    Reviewer -->|Review ends| Plan["Standalone plan with readiness and review status"]
    Plan -->|Ready and authorized by you| Implementation["Implementation agent starts in a fresh context"]
```

The planner resumes the same reviewer session across CLI review rounds. The delivered plan records scope, ordered steps, dependencies, and verification, even if review stops before agreement or implementation is blocked.

## What it does

- Investigates the issue, comments, related tickets, dependencies, existing code and tests.
- Refines requirements and acceptance criteria, distinguishes hard blockers from follow-ups, and proposes the smallest complete solution.
- Produces exact drafts for justified issue edits, sub-issues, dependency links and comments.
- For larger work, evaluates which deliverables can be implemented and verified separately, which existing issues cover them, and where integration needs a prerequisite.
- Keeps the original coding agent as planner. A separate reviewer checks the ticket, technical plan and tracker proposals; the planner evaluates each finding on evidence and sends the revision back to the same reviewer session.
- Saves the reviewed plan, decision history and hashes. Stops on agreement, an unresolved decision, stalemate, failure or the round limit.
- Never starts implementation or mutates issue trackers by default. Tracker actions require separate explicit authorization.

## Installation

Install PlanFirst globally for Codex and Claude Code.

```sh
npx skills add sedatbasar/plan-first --skill plan-first -g -a codex -a claude-code
```

Keep just the corresponding `-a` option to install for one agent. Omit `-g` to install in the current project.

The installer requires Node.js 22.20 or later. The review bridge runs on macOS and Linux with Python 3.9 or later and uses the Python standard library. WSL remains untested. For CLI review, install and sign in to the selected reviewer separately. If Codex is the reviewer, run the workflow from a Git working tree with `git` available on `PATH`.

For manual installation, clone this repository and copy the entire `skills/plan-first` directory into `~/.agents/skills/` for Codex or `~/.claude/skills/` for Claude Code.

## Quick start

In Codex:

```text
$plan-first Plan GitHub issue #204.
```

In Claude Code:

```text
/plan-first Plan GitHub issue #204.
```

A ticket URL, pasted requirements, free-form feature description or existing plan can also be used. See [When to use PlanFirst](#when-to-use-planfirst) for more examples.

The planner uses local repository access and any authorized tracker tools, such as `gh` for GitHub. You can paste ticket contents directly if tracker access is unavailable.

PlanFirst follows the repository's plan convention and falls back to a path such as `docs/plans/issue-204-browser-e2e.md`. You can request a specific path or a private-only plan.

By default Codex uses Claude Code as reviewer and Claude Code uses Codex. No extra planner session is launched. Each run starts a new independent reviewer conversation and resumes that specific session across rounds. If either CLI is unavailable, use explicitly selected independent subagent/manual relay or clearly labeled self-review; no fake consensus.

## When to use PlanFirst

Use PlanFirst when you want to create, substantially revise, or independently review an implementation plan.

```text
Create an implementation plan for migrating from REST to GraphQL.
Rework the plan at docs/migration.md for a phased rollout with a rollback gate in each phase.
Independently review the implementation plan at docs/migration.md.
```

The following requests stay outside the planning and independent review workflow, even when they refer to an `ALIGNED` plan.

```text
Is the ALIGNED plan at docs/migration.md ready to implement?
Does issue #219 still block the integration step?
Does proposed tracker action T01 need to happen before implementation starts?
Why does the plan put the backfill before the cutover?
Implement the plan at docs/migration.md.
Continue implementing step 2 of the plan.
```

For readiness and blocker checks, the agent inspects only the relevant parts of the plan and the current evidence needed to answer, then reports the findings. The plan and its review history are preserved unless you explicitly request a revision. If the agent finds a material discrepancy, it reports the impact and recommends a targeted revision or a new PlanFirst review cycle, leaving that decision to you.

## Choose your reviewer

Natural-language examples:

```text
Use Claude Opus as reviewer with high effort.
Use Codex as reviewer with high reasoning effort.
Use the same model as the planner in a new independent session.
Use the same CLI with its default model, in a new independent session.
Use at most five review rounds.
```

Review with the same CLI requires the planner host to allow a separate native session. Exact same-model review also requires the actual planner model ID. The skill passes the requested model in CLI arguments and reports the running model as unknown when the CLI provides no identity. Native client settings, auto-memory, model availability and upstream fallback still apply.

Optional global config (`~/.config/plan-first/config.json`, or under `$XDG_CONFIG_HOME`):

```json
{
  "reviewer": {
    "adapter": "auto",
    "model": "default",
    "effort": "default"
  },
  "maxRounds": 3,
  "timeoutSeconds": 600
}
```

Explicit per-run choices override a user-selected trusted config/profile file, then global config, then defaults. Model names and effort values are passed to native CLI flags; the CLI must support them. Settings are fixed for each run. See [configuration](skills/plan-first/references/configuration.md) and [CLI bridge workflow](skills/plan-first/references/cross-model.md).

| Reviewer backend                                  | Status                                             |
| ------------------------------------------------- | -------------------------------------------------- |
| Codex CLI                                         | Built in; offline integration tested with fake CLI |
| Claude Code                                       | Built in; offline integration tested with fake CLI |
| Same native CLI/model, fresh context              | Built in; exact model request requires known ID    |
| Pi, ACP/acpx, other agent adapters                | Not built in; contributor extension points         |
| Multiple reviewers / arbitrary executable plugins | Not implemented                                    |

## Outputs

The deliverable is one Markdown file you can read in the repository and include in a commit if you choose. It contains the implementation plan, acceptance checks, related work and exact proposed tracker actions, along with the actual review outcome. An interrupted review can still deliver a draft labeled with its status. PlanFirst protects existing plan files and requires authorization to replace them. [Synthetic example](examples/PLAN.md)

Review logs, draft snapshots, evidence and machine state live in a private archive outside the repository. The final plan includes the draft hash, review summary, and model and effort details when available. [Output contract](skills/plan-first/references/plan-format.md)

The eleven sections are shared by LIGHTWEIGHT, STANDARD and DETAILED plans. The planner adjusts their depth to the task, while the bridge checks new CLI review drafts for the required sections and action payloads. The reviewer checks whether the proposals and dependency directions are sound. [Canonical template](skills/plan-first/assets/PLAN.template.md)

Review agreement is distinct from readiness. An aligned plan can still be blocked by an external prerequisite. Review approval does not authorize coding or tracker changes. A user can separately authorize selected reviewed actions (e.g. `Apply T01 and T03`); the planner must revalidate current tracker state and permissions before applying them.

## Security and compatibility

This is a pre-release. Offline tests use synthetic CLI output and do not establish live compatibility with any specific CLI build. Live smoke tests with your installed authenticated CLIs are required before relying on it. The skill passes ticket/plan evidence and grants the reviewer local repository read access. Only use approved providers with approved data, check native hooks/MCP/plugins/managed settings, and do not bypass sandbox or approvals. Read-only flags are not a complete security boundary. See [SECURITY.md](SECURITY.md).

Use Python 3.9 or newer, ideally a currently maintained Python version. Run offline tests:

```sh
python3 -m unittest discover -s skills/plan-first/scripts/tests -v
python3 tools/validate_skill.py skills/plan-first
```

## Contributing

The core workflow is intentionally independent of transport. The native adapter registry is small and requires no extra Python packages. See [CONTRIBUTING.md](CONTRIBUTING.md) and [adapter development](skills/plan-first/references/adapter-development.md). See [design notes](skills/plan-first/references/design-notes.md) for inspiration from related projects; no upstream code was intentionally vendored.

## License

PlanFirst is distributed under the MIT license. A copy of the license ships with the installed skill. [LICENSE](LICENSE)
