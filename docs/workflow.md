# Komdosh Orchestrate workspace setup

[Architecture](../plugins/komdosh-architecture) and [Developer](../plugins/komdosh-developer) work in a single chat. This guide covers [Orchestrate](../plugins/komdosh-orchestrate), which delegates work to agents.

## Select one workflow

Put this rule in user instructions or another scope loaded from every project and linked worktree. A nested repository may start without its parent workspace's instructions.

```md
Use only skills enabled in this chat. Never search for or load disabled or missing skills from disk.
Before selecting a skill for live work, read applicable workspace and project instructions from outermost to nearest. For a linked worktree include the source checkout's workspace rules. Prefer AGENTS.override.md over AGENTS.md in the same directory.
Honor explicit choices and dedicated review routes. Otherwise choose one entry point before reading any skill.
- Go directly to `$komdosh-orchestrate:orchestrate` for a direct “fully autonomously implement <task>” request, multi-stage implementation, a delegated fix with independent testing or a delegated release decision. Skip Developer. Quoting a trigger, setup or review alone starts no implementation.
- For a single-chat fix, contract edit, migration, retry review or short plan to reuse results and rerun tests, use `$komdosh-developer:engineering-standards`.
- For one trade-off or simple queue sizing, use `$komdosh-orchestrate:design`.
- For a system audit, cross-service rollout design, ADR or complex capacity plan, use `$komdosh-architecture:design`.
Read the selected skill once if allowed. Never load both designs for one decision.
Check which roles are available and what the target permits each to do. Where subagents may only retrieve cited context, the root implements and judges. Keep independent acceptance pending until an authorized non-author can decide.
For a tabletop release decision, run no commands, dispatch no agents and make no changes. Retain original superseded reports for audit only. Hold release for independent acceptance of the current attempt and a separate final verdict.
```

Deciding which tests to rerun before a release is a verification plan. Judging whether a delegated tester’s report still counts is an acceptance decision. A rollout design review stays read-only. When only one design skill is enabled, use it within its limits. If no suitable skill is available, follow the project’s ordinary workflow and flag any missing capability.

## Upgrade to Orchestrate 7

Keep active tasks on their original release, plan writer, role instructions and claims client. Preserve older cached releases before upgrading. New plans use [a separate final assignment](../plugins/komdosh-orchestrate/skills/orchestrate/references/todo.md#close-the-plan). For native Markdown sessions use Agent Tools 0.5.0 or a compatible writer. Refresh roles after installation. Keep old commands and verdict formats for earlier tasks.

## Optional agent roles

The plugin packages the role instructions with the skill. It can delegate through built-in agents immediately. To expose the named agent types to other workflows in a trusted project, run the bundled installer from the installed plugin directory (in a source checkout, first run `cd plugins/komdosh-orchestrate`). Use Python 3.11+ or Python 3.9–3.10 with `tomli` installed in its virtual environment. Rerun it after an upgrade. Add `--check` to detect missing or stale roles without writing. Open a new chat after installing or refreshing native roles. It writes regular TOML files, refreshes unmodified managed definitions and reports conflicts with local edits.

```sh
python3 skills/orchestrate/scripts/install_roles.py /path/to/workspace
```

In workspaces upgraded from 2.2, the installer also refreshes the previously registered `komdosh-qa` and `komdosh-delivery` names as compatibility aliases for tester and deployer. New workspaces receive the current names.

## Troubleshooting

- If the CLI lacks `plugin`, update the CLI through your usual distribution. If a skill is missing, check `codex plugin marketplace list` and `codex plugin list --marketplace komdosh-architect --json` in the same profile. Check the enabled version, use the qualified skill name and start a new chat.
- If a role is stale, run the installer with `--check` from the active package. A local edit to a current role blocks refresh. Preserve it, compare it with the packaged TOML and decide whether to retain the override or move it aside before reinstalling. Refresh one workspace at a time with no concurrent role editors. A disk refresh cannot change a running agent.
- Without native roles, Orchestrate can pass packaged instructions to built-in agents. Without subagents, independent acceptance remains pending. With the CLI, check whether your version offers `--subagents`. Developer supports single-chat implementation.
- Keep project instructions and approval rules in the project. Orchestrate works without Developer or Architecture. Use Developer explicitly for implementation checks or the full Architecture skill for a deeper design decision.

## Run multiple tasks

Use `$komdosh-orchestrate:show-progress` for a status check and `$komdosh-orchestrate:unstuck` to recover an interrupted task. To stop after the current iteration and prepare a fresh chat, use `$komdosh-orchestrate:pause`. See [run controls](../plugins/komdosh-orchestrate/README.md#control-a-run).

Open one chat per issue. Each root claims its issue and uses a separate worktree per repository by default. If you request an existing checkout, the chat claims its physical path before switching branches and holds it through final verification. Other participating sessions can use different worktrees in parallel. Their branches can still have merge conflicts. Agents recheck the integration base and affected tests when landing changes. Queue only overlapping operations on shared resources. The root releases each resource as soon as its operation and checks finish. Independent changes keep moving. Use the helper’s `queue`, `status` and `timeline` commands to inspect contention and stage times.

Configure a common local registry path in the umbrella AGENTS.md when using several repositories or clones. The [coordination guide](../plugins/komdosh-orchestrate/skills/orchestrate/references/parallel-sessions.md) covers duplicate tasks, resource keys, inspecting active claims and resuming an interrupted chat. Coordination applies to sessions using that registry. Start fresh chats after upgrading; existing sessions need the same workflow before they can participate.

## Adapt to a workspace

The plugin owns agent roles, scheduling independent work, claim ownership, feedback and acceptance. A workspace supplies the task source, resource names, verification tools and authorized delivery route through its existing AGENTS.md. A small project can use a plain-text task and local QA with no tracker, CI or release environment.

In the project's AGENTS.md route multi-stage implementation (including follow-ups that turn diagnosis into implementation and delivery) and direct `fully autonomously implement <task>` requests to `$komdosh-orchestrate:orchestrate` and explicitly request delegation. Link local issue sources, verification commands, approval rules and release procedures there. Use existing checks and owners. Add a stage only for a real dependency or required gate. For example, after candidate QA a release agent can wait for CI on the accepted SHA and return the deployed digest for live QA. Quoting the trigger in a setup or review request does not start a development run.

For a concrete example, a command-line tool might get its requirements from the prompt, use its test suite and an invocation on a sample file for QA, and publish packages only on an explicit release request. A multi-repository workspace can link a separate local policy from AGENTS.md for its task tracker, shared registry, acceptance environment and promotion rules. Both use the same installed plugin.

## Upgrade to Orchestrate 6.0

1. Preserve active work. Record the current installed version, task paths, owner and shared registry. Versioned cache directories can disappear on reinstall. For 5.x sessions, save the exact two standalone scripts in a private directory outside the cache and switch their commands there first, or finish those sessions before updating. For fresh 6.x tasks follow the workspace runtime override when configured, otherwise [pin the helpers](../plugins/komdosh-orchestrate/skills/orchestrate/references/runtime.md) when starting each task. Keep the same registry. Reconcile legacy alias keys as described [below](#upgrade-from-orchestrate-50).
2. Run `codex plugin marketplace upgrade komdosh-architect` and `codex plugin add komdosh-orchestrate@komdosh-architect`. Refresh [optional roles](#optional-agent-roles) from the installed package. Start a fresh chat for the new instructions. Do not mix role versions on one assignment.
3. Only for an explicitly authorized pre-6 plan migration, stop old writers, reconcile workers and live effects, back up the file privately and inspect `show`. Run `python3 "$helpers/todo.py" "$FILE" migrate` once. Verified items survive. Recheck their evidence. Reassign previous active work and obtain a new final verdict. Older helpers cannot write the new format. See the [command guide](../plugins/komdosh-orchestrate/skills/orchestrate/references/todo.md) for attempt tokens and `finish PASS EVIDENCE`.
4. Finish or reconcile any 5.x operations before switching their owner to 6.x. Keep using the original root identity. Existing grants do not expire. A new `run` owns its keys for that operation alone. Follow [recovery instructions](../plugins/komdosh-orchestrate/skills/orchestrate/references/parallel-sessions.md#measure-and-resume) for retained grants. Never release a key just because a client changed.

## Upgrade from Orchestrate 5.0

Finish active operations first. Inspect `status` with the old helper and release settled claims using their recorded keys. Resolve old alias claims before mixing clients. Keep the same registry. Use `--checkout DIR` for directories, including symlinks and subdirectories. Raw `checkout:` acquisitions now require the exact canonical key. Avoid spaces around the scope separator. After updating, refresh optional roles and start new chats. Existing skill commands are unchanged.

## Upgrade the design skill

Orchestrate 5 and Architecture 2 both use `design` as the skill name. Update the marketplace with `codex plugin marketplace upgrade komdosh-architect` and repeat the [install command](../README.md#install) for each plugin you use.

- Use `$komdosh-orchestrate:design` for the compact skill bundled with Orchestrate. Refresh [native roles](#optional-agent-roles) if you installed them so the planner uses the new name.
- Use `$komdosh-architecture:design` for the standalone Architecture plugin with 14 workflows.

Update prompts and workspace rules, then start a fresh chat.

## Upgrade from 3.x

Version 4 shortens the orchestration skill name to `orchestrate`. Update the marketplace and reinstall the same package.

```sh
codex plugin marketplace upgrade komdosh-architect
codex plugin add komdosh-orchestrate@komdosh-architect
```

Use `$komdosh-orchestrate:orchestrate` in prompts and workspace rules. Point any scripts that call the bundled helpers directly at `skills/orchestrate/scripts/`. Follow the [design skill instructions](#upgrade-the-design-skill) for the new design command and planner role.

## Upgrade from 2.x

Version 3 changes the Orchestrate package ID. The marketplace stays `komdosh-architect`. Finish any active work that uses the old plugin cache, then run these commands once.

```sh
codex plugin marketplace upgrade komdosh-architect
codex plugin add komdosh-orchestrate@komdosh-architect
codex plugin remove komdosh-architect@komdosh-architect
```

Update both the package and skill names in prompts and workspace rules. The current commands are `$komdosh-orchestrate:orchestrate` and `$komdosh-orchestrate:design`. If you installed [native roles](#optional-agent-roles), rerun the installer. It recognizes the previous package’s ownership markers and preserves local edits. Start a fresh chat.

## Upgrade from 1.x

The former architecture entrypoint is now `$komdosh-orchestrate:design`. Replace old prompts pointing to the `architecture` skill. Architecture references remain available during planning. Acceptance and delivery are now stages with accountable agents. Once the plugin is active, remove any superseded project-local orchestration skill and planner/QA definitions from that project.
