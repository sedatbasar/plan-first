# PlanFirst

**Think. Challenge. Align. Then build.**

Better engineering decisions before writing a single line of code.

An Agent Skill for ticket refinement, scope-controlled implementation planning and independent, persistent AI review. It challenges the ticket itself, not just the proposed implementation.

## What it does

- Investigates the issue, comments, related tickets, dependencies, existing code and tests.
- Refines requirements and acceptance criteria, distinguishes hard blockers from follow-ups, and proposes the smallest complete solution.
- Produces exact drafts for justified issue edits, sub-issues, dependency links and comments.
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
$plan-first Plan GitHub issue #204. Do not implement.
```

In Claude Code:

```text
/plan-first Plan GitHub issue #204. Do not implement.
```

A ticket URL, pasted requirements, free-form feature description or existing plan can also be used.

```text
$plan-first Plan a migration from REST to GraphQL. Do not implement.
$plan-first Review the existing plan at docs/migration.md.
```

The planner uses local repository access and any authorized tracker tools, such as `gh` for GitHub. You can paste ticket contents directly if tracker access is unavailable.

By default Codex uses Claude Code as reviewer and Claude Code uses Codex. No extra planner session is launched. Each run starts a new independent reviewer conversation and resumes that specific session across rounds. If either CLI is unavailable, use explicitly selected independent subagent/manual relay or clearly labeled self-review; no fake consensus.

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

The bridge stores private run artifacts outside the repository: `state.json`, `ticket-context.md`, numbered plan/review/evidence files, `PLAN.md` and `REVIEW-LOG.md`. The final plan includes readiness, dependencies, AC-to-test mapping, implementation steps and exact proposed tracker actions. See the [synthetic example](examples/PLAN.md) and [canonical template](skills/plan-first/assets/PLAN.template.md).

| Artifact        | Purpose                                                                                                         |
| --------------- | --------------------------------------------------------------------------------------------------------------- |
| `PLAN.md`       | Standalone reviewed plan for humans and a fresh implementation agent; all tracker action payloads are included. |
| `REVIEW-LOG.md` | Private chronological review trail and findings.                                                                |
| `state.json`    | Private machine state and session IDs; never commit it.                                                         |

The eleven-section [output contract](skills/plan-first/references/plan-format.md) covers executive summary, ticket assessment, ticket actions, dependencies, scope, technical approach, implementation, verification, risks, review summary and definition of done. LIGHTWEIGHT, STANDARD and DETAILED plans share the same required sections; the planner adapts their depth to risk and complexity. The bridge checks structure before contacting a reviewer; semantic quality still depends on independent review. Final metadata is added without rewriting the reviewed draft.

### Upgrading from Ticket Planning (v4)

Install `plan-first` as a new skill. Remove the old skill or old symlink only after completing or explicitly abandoning any in-progress old runs. Old state is intentionally incompatible; start a new review for the new format. If desired, inspect and copy the old `ticket-planning/config.json` to the new `plan-first/config.json` under your config directory. No automatic config or state migration is performed.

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
