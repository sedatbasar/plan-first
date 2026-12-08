# Reviewer configuration

No setup file required. Default Codex -> Claude, Claude -> Codex, using native CLI default model and effort. Both CLIs must be installed/authenticated for cross-CLI review; same-adapter review needs only that CLI. No silent fallback.

## Precedence

The helper resolves settings at `init`, archives them in `state.json`, and reuses them for each review/retry. Highest first: explicit init flags (including user prompt choices), explicitly supplied `--config` file, global user config, built-in defaults. Configuration merges field by field. If changing adapter, explicitly set model/effort to appropriate values or `default` if inherited settings are incompatible. No automatic repository config loading: only use a project/profile file when the user trusts it and explicitly chooses it. Do not rewrite personal config without permission.

Global config: `$XDG_CONFIG_HOME/plan-first/config.json` or `~/.config/plan-first/config.json` if XDG_CONFIG_HOME is unset.

If upgrading from Ticket Planning v4, explicitly copy a trusted old `ticket-planning/config.json` to the new `plan-first/config.json` after inspecting it. Old configuration is not loaded automatically. Existing review runs are not migrated.

```json
{
  "reviewer": {"adapter": "auto", "model": "default", "effort": "default"},
  "maxRounds": 3,
  "timeoutSeconds": 600
}
```

Allowed adapters: `auto`, `codex`, `claude`, `same-as-planner`. `auto` maps Codex to Claude and vice versa. Other hosts must explicitly choose `codex` or `claude`. `same-as-planner` for adapter requires a supported native planner. `model` is a native CLI model ID/alias, `default` (omit model flag), or `same-as-planner`. `effort` accepts `default` or a supported native level. Available levels vary by model and CLI; surface errors, never silently drop flags. `maxRounds` 1-10, `timeoutSeconds` 1-3600. Unknown keys, shell strings, custom executables, environment overrides, and arbitrary flags are not accepted. No credentials in this file. Provider/account routing is the native CLI's configuration, not a new API client.

## Per-run overrides

Append to the normal `init` command:

- `--reviewer claude --model opus --effort high`: Claude alias and effort (if supported).
- `--reviewer codex --model default --effort high`: default Codex model, explicit effort.
- `--reviewer same-as-planner --model default --effort default`: same CLI, fresh session; NOT necessarily the same model.
- `--reviewer same-as-planner --model same-as-planner --planner-model <actual-model-id>`: request the known planner model in a fresh context. Obtain the ID from trustworthy host/session metadata or the user; do not derive it from an alias, environment guess or default. If unknown, ask for it or offer explicitly labeled same-CLI/default-model review. Never silently substitute.
- `--config /path/to/trusted-profile.json --max-rounds 5`: optional profile/project file, explicit flags override it.

Same-model requests pin the requested ID on each native invocation; this does not guarantee that upstream never reroutes. The bridge logs requested settings, not invented actual models. Claude `modelUsage` keys when available indicate reported usage (possibly multiple models); if a same-model request is inconsistent with reported usage, fail closed. Codex JSONL does not reliably expose resolved model ID; runtime identity is unknown unless independently verified. Do not claim exact identity or diversity from CLI names or requested strings. If verified identity is required and unavailable, stop or report incomplete. A fresh session shares repository and native config; native auto-memory can still influence it.

Use `--planner-model` and `--planner-effort` to record known settings of the active planning session from trustworthy session metadata or the user. These values are labeled as supplied in the delivered plan. Omit either flag when its value is unknown.

Inspect `init` JSON / `status` before review. Do not edit state to switch settings; start a new approved run. Check installed CLI versions and native settings/permissions. The user must approve effective provider(s), not just CLI names. Never bypass mandatory policies.

References: https://developers.openai.com/codex/cli/reference/ ; https://learn.chatgpt.com/docs/config-file/config-reference ; https://code.claude.com/docs/en/cli-reference .
