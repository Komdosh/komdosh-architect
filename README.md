![Komdosh plugins for Codex. Architect builds and verifies changes, Architecture designs systems, and Developer reviews code.](docs/assets/komdosh-architect-social.png)

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#choose-a-plugin">Choose a plugin</a> ·
  <a href="#example-prompts">Example prompts</a> ·
  <a href="docs/workflow.md">Workspace setup</a> ·
  <a href="LICENSE">MIT license</a>
</p>

**One agent writes the change. Another checks whether it works.**

Komdosh Architect is a [Codex plugin](plugins/komdosh-architect) that turns a bug report or feature request into a plan, a patch, and an independent test report. The main chat coordinates the work. A separate tester checks the final revision against your acceptance criteria and flags anything it couldn't verify.

Need a design review or a second opinion on a diff? The [two optional plugins](#choose-a-plugin) work on their own.

## Quick start

Add the marketplace and install the development plugin with the Codex CLI.

```sh
codex plugin marketplace add https://github.com/Komdosh/komdosh-architect.git
codex plugin add komdosh-architect@komdosh-architect
```

Open a fresh Codex chat in your project. Give it a specific outcome and say where to stop.

```text
$komdosh-architect:komdosh-orchestrate
Fix duplicate webhook processing. Reproduce the bug by sending the
same event twice, then test two deliveries arriving at the same time.
Both cases should create exactly one order. Keep the patch local.
```

For this task, look for a test that failed before the fix, the result of both delivery scenarios, and the exact revision or diff the tester checked. If the test environment can't run concurrent requests, that part stays open.

<details>
<summary>Try it in this repository with a small, local task</summary>

Open a clone of this repository in Codex. The queue tests use temporary SQLite databases and Python's standard library.

```text
$komdosh-architect:komdosh-orchestrate
Add a regression test for the queue filter in tests/test_session_claims.py.
Start two waiters, one for dev:a and one for dev:b. Verify that queue dev:a
returns only the first waiter and that the unfiltered queue still shows both.
Use a temporary registry. Leave the diff uncommitted.
```

Run the focused suite yourself from the repository root with Python 3.11 or later.

```sh
python3 -B -m unittest discover -s tests -p test_session_claims.py
```

</details>

## Choose a plugin

All three plugins work independently. The development plugin includes a compact architecture skill, so you can start with one install.

| What you want to do | Plugin | What you get |
| --- | --- | --- |
| Implement a feature or fix a bug | [Komdosh Architect](plugins/komdosh-architect/skills/komdosh-orchestrate/SKILL.md) | A plan, parallel work where dependencies allow it, and an independent check of the final change |
| Decide how a system should work | [Komdosh Architecture](plugins/komdosh-architecture) | [14 design and review workflows](plugins/komdosh-architecture/skills/komdosh-design/references/workflows/README.md) covering service boundaries, data, capacity, diagrams, and architecture decisions |
| Review the risks in a change | [Komdosh Developer](plugins/komdosh-developer) | [Engineering checks](plugins/komdosh-developer/skills/engineering-standards/SKILL.md) for callers, contracts, migrations, data protection, testing, and releases |

After adding the marketplace, pick the command for the plugin you want. Open a fresh chat after installation.

```sh
codex plugin add komdosh-architecture@komdosh-architect
```

```sh
codex plugin add komdosh-developer@komdosh-architect
```

To update, run `codex plugin marketplace upgrade komdosh-architect`, then repeat the install command for each plugin you use.

## Example prompts

The same webhook bug raises different questions before implementation and during review.

### Trace the current design

Use the [compact design skill](plugins/komdosh-architect/skills/komdosh-design/SKILL.md) included in the development plugin.

```text
$komdosh-architect:komdosh-design
Trace a webhook from receipt to order creation. Where do we acknowledge
delivery, and what happens if the worker crashes just before that point?
Cite the relevant code. Keep this read-only.
```

### Compare two designs

```text
$komdosh-architecture:komdosh-design
Compare a unique constraint on event IDs with a separate inbox table.
Draw the retry path for each. Recommend one based on our transaction
boundaries and how long the provider retries failed deliveries.
```

### Review the patch

```text
$komdosh-developer:engineering-standards
Review this diff for duplicate orders during a rolling deployment.
Can an old worker and a new worker process the same event? Show the
failure sequence and identify the smallest test that would catch it.
```

## How parallel work stays independent

Two chats can edit the same service in separate Git worktrees. If both need the same deployment target, the second waits its turn. A third chat targeting a different environment can proceed independently.

On one machine, chats coordinate through a shared SQLite registry. The [coordination guide](plugins/komdosh-architect/skills/komdosh-orchestrate/references/parallel-sessions.md) explains how to inspect the queue, measure waits, and resume interrupted work.

Your `AGENTS.md` supplies project conventions, test commands, and approval rules. Delivery requires authorization. The tester checks the deployed artifact and live behavior when the task calls for them.

See [workspace setup](docs/workflow.md) for optional agent roles and the `fully autonomously implement` shortcut. Subagents share your Codex plan allowance.

## Contribute

Found a case the tester missed? [Open an issue](https://github.com/Komdosh/komdosh-architect/issues/new) with a minimal prompt, the plugin version, and the expected and observed behavior. Remove credentials and private project details.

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

For workflow changes, try a disposable task in a fresh workspace. Check the result yourself and include what you observed in your pull request.

</details>

[MIT license](LICENSE)
