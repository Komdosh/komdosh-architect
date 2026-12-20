# Komdosh Architect

![Komdosh Architect for Codex: plan, build, verify](docs/assets/komdosh-architect-social.png)

**Give Codex the whole task. Get back a change with evidence.**

Komdosh Architect is an open-source [Codex plugin](plugins/komdosh-architect) for changes that need more than a patch. It plans around dependencies, assigns independent work, and has a separate tester check the integrated result. Use the architecture skill when you want a design or review without implementation.

[Quick start](#quick-start) · [How it works](#how-it-works) · [Workspace setup](docs/workflow.md) · [Report an issue](https://github.com/Komdosh/komdosh-architect/issues) · [MIT License](LICENSE)

## Quick start

With the Codex CLI installed:

```sh
codex plugin marketplace add https://github.com/Komdosh/komdosh-architect.git
codex plugin add komdosh-architect@komdosh-architect
```

Open a fresh Codex chat in your project. To hand off implementation, start the request with **fully autonomously implement** followed by the issue key or the outcome you want. Or invoke `$komdosh-architect:komdosh-orchestrate` directly. For architecture work, use `$komdosh-architect:komdosh-design`.

Already installed? Run `codex plugin marketplace upgrade komdosh-architect` and install the plugin again. See [workspace setup](docs/workflow.md) for optional named roles and parallel-session coordination.

### Optional architecture plugin

[Komdosh Architecture](plugins/komdosh-architecture) provides [14 detailed design and review workflows](plugins/komdosh-architecture/skills/komdosh-design/references/workflows/README.md). You can install it on its own or alongside the development plugin. After adding or upgrading the marketplace, run `codex plugin add komdosh-architecture@komdosh-architect` and open a fresh chat.

Use `$komdosh-architecture:komdosh-design` for the detailed workflows. The development plugin still includes the shorter `$komdosh-architect:komdosh-design` skill.

### Optional engineering standards plugin

[Komdosh Developer](plugins/komdosh-developer) provides [engineering standards](plugins/komdosh-developer/skills/engineering-standards/SKILL.md) for implementation and review across technology stacks. Use `$komdosh-developer:engineering-standards` to check change impact, API and event compatibility, data migrations, verification, release safety and data protection.

You can install it independently of the other plugins. After adding or upgrading the marketplace, run `codex plugin add komdosh-developer@komdosh-architect` and open a fresh chat.

## How it works

| Stage | What you get |
| --- | --- |
| Plan | Acceptance criteria, affected components, and a dependency-aware plan. If the bug is unclear, investigation comes first. |
| Build | One implementer for a focused change; parallel work only when write scopes and dependencies allow it. |
| Verify | A separate tester checks the final revision against the criteria and reports what passed, failed, or was not verified. |
| Deliver | When authorized, delivery follows the project's existing release path. A push or green build is not reported as a verified deployment. |

The plugin reads project guidance rather than imposing a language, framework, or CI system. It uses Codex's built-in agent capabilities and your existing ChatGPT sign-in. Agent work uses the same plan allowance.

## Explore the plugin

- [Orchestration workflow](plugins/komdosh-architect/skills/komdosh-orchestrate/SKILL.md) for implementation and verification.
- [Architecture workflow](plugins/komdosh-architect/skills/komdosh-design/SKILL.md) for boundaries, contracts, diagrams, reliability and design decisions.
- [Workspace setup](docs/workflow.md) for agent roles, parallel work and release policy.

## Contribute

If a workflow misses a check, makes an assumption that does not fit your repo, or gets in your way, [open an issue](https://github.com/Komdosh/komdosh-architect/issues). Include what you asked Codex to do, what happened, and the plugin version. Leave out credentials and private project details.

If this helps you hand off work with more confidence, star the repo so you can find it again.

## Validate changes

The repository validator uses Python 3.11+ and PyYAML to parse the same metadata shipped to Codex. From the repository root, run the checks in a temporary virtual environment.

```sh
validation_env="$(mktemp -d)"
python3 -m venv "$validation_env"
"$validation_env/bin/python" -m pip install 'PyYAML>=6,<7'
"$validation_env/bin/python" scripts/validate_marketplace.py
"$validation_env/bin/python" -B -m unittest discover -s tests
git diff --check
```

Exercise the installed workflow from a fresh workspace using a disposable task, and verify an observable result independently of the workers. Roles and their routing are in [the orchestrator](plugins/komdosh-architect/skills/komdosh-orchestrate/SKILL.md).
