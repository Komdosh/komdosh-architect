![Komdosh plugins for Codex. Architecture designs systems, Developer builds and tests code, and Orchestrate coordinates agents.](docs/assets/komdosh-architect-social.png)

<p align="center">
  <a href="#choose-a-plugin">Choose a plugin</a> ·
  <a href="#install">Install</a> ·
  <a href="#one-bug-three-ways-to-tackle-it">Example prompts</a> ·
  <a href="docs/workflow.md">Workspace setup</a> ·
  <a href="#contribute">Contribute</a>
</p>

# Komdosh plugins for Codex

A webhook arrives twice and creates two orders. Do you need to decide where to prevent duplicates, fix the handler yourself with Codex, or put a team of agents on the bug?

## Choose a plugin

Each plugin works independently. Pick the one that matches the work you want to do in this chat.

| Plugin | Use it when… | What you get |
| --- | --- | --- |
| [Architecture](plugins/komdosh-architecture) | You need a system audit, cross-service rollout design, ADR or complex capacity plan. | A recommendation grounded in your code and contracts, with trade-offs and diagrams where useful. |
| [Developer](plugins/komdosh-developer) | You’re fixing or reviewing a change in one chat, or deciding which tests to rerun. | A patch and focused tests, review findings or a verification plan that preserves valid results. |
| [Orchestrate](plugins/komdosh-orchestrate) | You want to delegate a fix with independent testing or assess a delegated release. | A separate tester’s verdict on the final revision, or a read-only decision on the evidence you supply. |

For one trade-off or a simple calculation such as sizing workers for a queue, use `$komdosh-orchestrate:design`. An explicit choice takes precedence. For [automatic selection](docs/workflow.md#select-one-workflow), choose one entry point before reading any skill.

## Install

Add the marketplace once with the Codex CLI.

```sh
codex plugin marketplace add https://github.com/Komdosh/komdosh-architect.git
```

Choose one or more plugins. Run the corresponding commands, then open a fresh chat in your project. Use a Codex CLI with `codex plugin` support. Orchestrate needs subagents for independent acceptance and Python 3.9+ with SQLite for local coordination. Its [native roles](docs/workflow.md#optional-agent-roles) are optional.

| Plugin | Command |
| --- | --- |
| Architecture | `codex plugin add komdosh-architecture@komdosh-architect` |
| Developer | `codex plugin add komdosh-developer@komdosh-architect` |
| Orchestrate | `codex plugin add komdosh-orchestrate@komdosh-architect` |

Check installed versions with `codex plugin list --marketplace komdosh-architect --json`. Use the full names below to distinguish the two design skills. [Troubleshooting](docs/workflow.md#troubleshooting) covers missing commands and stale roles.

The marketplace and GitHub repository are both named `komdosh-architect`. Using a previous version of the [design skill](docs/workflow.md#upgrade-the-design-skill) or upgrading Orchestrate from [3.x](docs/workflow.md#upgrade-from-3x) or [2.x](docs/workflow.md#upgrade-from-2x)? Update your prompts and workspace rules as well. Upgrading from [Orchestrate 5.0](docs/workflow.md#upgrade-from-orchestrate-50)? Reconcile legacy checkout keys first. Moving to [Orchestrate 6.0](docs/workflow.md#upgrade-to-orchestrate-60)? Preserve active helpers and migrate older plans explicitly. Before [upgrading to Orchestrate 7](docs/workflow.md#upgrade-to-orchestrate-7), preserve cached versions and the original writers for active tasks. For routine updates, run `codex plugin marketplace upgrade komdosh-architect` and repeat the install command for each plugin you use. Refresh any installed native roles and start a fresh chat.

## One bug, three ways to tackle it

Suppose a payment provider retries a webhook after a timeout. The first request might still be running when the second arrives. Choose any one of these prompts.

### Architecture · Where should we prevent duplicates?

```text
$komdosh-architecture:design
Trace the payment webhook from receipt to order creation. Compare a
unique constraint on orders with a separate inbox table. Show what
happens if a worker crashes after committing but before acknowledging
the event. Recommend a design and cite the code. Keep this read-only.
```

Look for the transaction boundary and the key that identifies a retry. Explore the [14 architecture workflows](plugins/komdosh-architecture/skills/design/references/workflows/README.md) for deeper work on data ownership, service boundaries, capacity and more.

### Developer · How do I fix this handler?

```text
$komdosh-developer:engineering-standards
Reproduce the duplicate order with a failing test. Fix the handler
using our existing persistence conventions. Test sequential retries,
concurrent retries, and two distinct payments from the same customer.
Run the relevant tests and leave the patch uncommitted.
```

The first two cases should each create one order. The third should create two. If you already have a patch, ask Developer to review the diff for races during a rolling deployment. The [engineering standards](plugins/komdosh-developer/skills/engineering-standards/SKILL.md) cover both implementation and review.

### Orchestrate · Who implements and who verifies?

```text
$komdosh-orchestrate:orchestrate
Delegate the duplicate-order fix. Have the team reproduce the bug,
implement the fix and independently verify the integrated patch.
Retries of one payment must create one order even under concurrency.
Distinct payments must still create separate orders. Keep it local.
```

The main chat plans the work and delegates independent tasks in parallel. A separate tester checks the final revision against the acceptance criteria. If concurrent delivery couldn’t be tested, the report should say so.

During a run, ask `$komdosh-orchestrate:show-progress` for verified results by stage and a time estimate. If the run appears stuck, use `$komdosh-orchestrate:unstuck` to check what is still running and resume safely. Use `$komdosh-orchestrate:pause` to finish the current iteration, deliver authorized changes and [prepare a fresh chat](plugins/komdosh-orchestrate/README.md#control-a-run).

The [compact design skill](plugins/komdosh-orchestrate/skills/design/SKILL.md) also works on its own. For example, ask `$komdosh-orchestrate:design` how many workers can clear a webhook backlog by a deadline while new events keep arriving.

<details>
<summary>Try it in this repository with a small, local task</summary>

Open a clone of this repository in Codex. The queue tests use temporary SQLite databases and Python's standard library.

```text
$komdosh-orchestrate:orchestrate
Delegate a check of the queue filter in tests/test_session_claims.py.
Verify that filtering by either key of a two-key ticket returns that
ticket exactly once. Add a missing case if needed. Have a separate
tester verify the result. Use a temporary registry and keep it local.
```

Run the focused suite yourself from the repository root with Python 3.11 or later.

```sh
python3 -B -m unittest discover -s tests -p test_session_claims.py
```

</details>

## How Orchestrate handles parallel work

Two chats can edit the same service in separate Git worktrees. If both need the same deployment target, the second waits its turn. A third chat targeting a different environment can proceed independently.

On one machine, chats coordinate through a shared SQLite registry. The [coordination guide](plugins/komdosh-orchestrate/skills/orchestrate/references/parallel-sessions.md) explains how to inspect the queue, measure waits, and resume interrupted work.

Your `AGENTS.md` supplies project conventions, test commands, and approval rules. Delivery requires authorization. The tester checks the deployed artifact and live behavior when the task calls for them.

See [workspace setup](docs/workflow.md) for optional agent roles and the `fully autonomously implement` shortcut. Subagents share your Codex plan allowance.

## Contribute

Found a problem with a plugin? [Open an issue](https://github.com/Komdosh/komdosh-architect/issues/new) with a minimal prompt, the plugin version, and the expected and observed behavior. Remove credentials and private project details.

<details>
<summary>Validate changes</summary>

Run the marketplace validator and test suite from the repository root with Python 3.11 or later.

```sh
validation_env="$(mktemp -d)"
python3 -m venv "$validation_env"
"$validation_env/bin/python" -m pip install 'PyYAML>=6,<7'
"$validation_env/bin/python" scripts/validate_marketplace.py
"$validation_env/bin/python" -B -m unittest discover -s tests
git diff --check
```

For workflow changes, use the [release evaluation cases](docs/evaluations.md) in a fresh workspace. Check the result yourself and include what you observed in your pull request.

</details>

[MIT license](LICENSE)
