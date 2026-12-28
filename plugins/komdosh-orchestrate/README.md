# Komdosh Orchestrate

Give the [orchestration skill](skills/orchestrate/SKILL.md) a goal, constraints and a stopping point. It identifies the outcome a user needs, tests the riskiest assumption early and delegates independent work. For a feature, a separate tester tries the workflow without the author's walkthrough, checks the requirements and reports the most consequential failure they can reproduce.

```text
$komdosh-orchestrate:orchestrate
Add CSV export to the orders page. Split the API and UI work once
the contract is clear. Have a separate tester export filtered orders
and check row count, Unicode and quoted fields. Stop before publishing.
```

For a [small local fix](skills/orchestrate/SKILL.md#delegate-a-small-local-fix), one implementer reproduces and fixes the issue. A separate tester checks the resulting patch and receives the final assignment in the same thread. That decision stays separate from the test report.

For a release decision from supplied facts alone, describe the candidates, attempts and evidence. Orchestrate gives the decision and next steps without running commands. Keep superseded reports for audit. A copied report or green CI cannot establish independent acceptance of a changed candidate.

## Moving to 7.0

New plans require a [final assignment and tester receipt](skills/orchestrate/references/todo.md#close-the-plan). Keep an active plan on its original pinned writer and procedure. Reinstalling can remove older cached versions. Follow the [upgrade steps](https://github.com/Komdosh/komdosh-architect/blob/main/docs/workflow.md#upgrade-to-orchestrate-7), back up active versions outside the cache and verify their paths and contents after installation.

## Moving to 6.0

Follow the [upgrade procedure](https://github.com/Komdosh/komdosh-architect/blob/main/docs/workflow.md#upgrade-to-orchestrate-60) for running tasks. Version 6 changes the checklist format, assignment commands and recovery of interrupted operations. Resume active tasks with their original helpers. Moving an inactive older plan to the version 6 Python writer requires explicit migration.

## What happens during a run

- Before substantial changes the team checks whether existing features suffice and estimates costs at 10× volume. Acceptance covers material storage, network and SQL costs on comparable inputs.
- One implementer normally owns diagnosis through a tested candidate. The team groups related errors before rebuilding and shares one observer that reports changes. Expected baseline failures and unexpected errors are recorded separately. Missing measurements stay unknown.
- The main chat plans known changes directly. A planner investigates uncertain dependencies. The [compact design skill](skills/design/SKILL.md) can resolve one trade-off or size a single queue without starting an implementation run.
- The main chat shows a TODO list with a check for each result. When jobs compete at equal priority, it [finishes ready outcomes first](skills/orchestrate/SKILL.md#choose-the-next-work) and checks that the whole group fits. Disjoint work continues. The [coordination guide](skills/orchestrate/references/parallel-sessions.md) explains admission and shared resources.
- New assignments explicitly start with fresh context (`fork_turns="none"`) unless essential context cannot transfer safely and sharing history is permitted. Repairs go back to the same specialist when available. One owner shares each expensive result. [Effective inputs](skills/orchestrate/SKILL.md#share-evidence-once) determine which checks to repeat. Required CI stays bound to its candidate.
- The tester checks the final revision. The main chat reports what passed, what failed and what remains unverified. Delivery follows your workspace rules and requires authorization.

For multi-stage work the root uses the workspace runtime or the default [Markdown checklist helper](skills/orchestrate/references/todo.md) before assigning implementation. Every substantive update separates plan progress from the observed user outcome. Assignments carry attempt tokens so a late reply cannot verify a replacement assignment. Writes report progress and changed IDs. Use `show` for the whole plan. The root checks the tester's separate verdict against the final candidate and [closes the plan](skills/orchestrate/references/todo.md#close-the-plan) only after both `finish` and `check` succeed.

When scope grows, updates distinguish the original work from additions. After 20 minutes without an accepted outcome for an active goal, the root checks the blocker and next action during the run. A healthy build keeps running. The [private handoff](skills/orchestrate/references/todo.md#change-stage-or-scope) retains timing, permissions, ownership and evidence across stage changes. Running tasks keep their pinned helpers.

For a performance goal, the team [checks each proposed trial](skills/orchestrate/references/todo.md#decide-the-next-trial) against the remaining gap, useful gain and stop conditions. A trial can finish while the goal remains unmet.

## Control a run

The root uses the first two skills when you ask for status or a run stalls. You can also use them in an ordinary chat without starting orchestration.

| Request | What to expect |
| --- | --- |
| [`$komdosh-orchestrate:show-progress`](skills/show-progress/SKILL.md) How far along are we? | A read-only check of verified work by stage, blockers, the next milestone and a time range when there is enough evidence. |
| [`$komdosh-orchestrate:unstuck`](skills/unstuck/SKILL.md) The build stopped reporting. Continue. | Check the original job before retrying. Reconnect if running, recover its result if finished, or diagnose the failure and resume within existing permissions. |
| [`$komdosh-orchestrate:pause`](skills/pause/SKILL.md) Finish this iteration and pause. | Finish work already underway, push and deploy what passes the required gates within scope, and save an English restart plan and prompt. |

Paste the saved prompt into a fresh chat with access to the same workspace. The new session checks for changes in scope, ownership, repository heads, CI and deployments. It reconciles the plan before resuming. Unverified delivery stays open.

## Example plan and update

Suppose the CSV contract is settled and two of three sample orders match the filter.

| TODO | Result and check | Depends on |
| --- | --- | --- |
| T1 | The API exports exactly the two matching order IDs in the fixture. | Ready |
| T2 | Clicking Export sends the selected filter in the UI request test. | Ready |
| T3 | An independent tester downloads the CSV through the UI and parses two matching rows with Unicode and embedded quotes intact. | T1, T2 |

T1 and T2 each verify only their own result. Run the download once both are ready. Other scenarios can proceed independently. At final acceptance, check coverage against the full request and reuse results that still match.

A bookkeeper should be able to open the saved file in the intended tool. If downloads can be interrupted, check whether a partial file looks complete and whether a retry keeps the filter. Send a reproduced defect back to the owner. Keep new product requests separate.

> About 50% complete, 2 of 4 items verified. T1 and T2 passed. The download lost an embedded quote, so I added T4 to fix the round trip. T3 now waits for T4. I'll repeat the download on the repaired version.

Updates show the verified count alongside an estimate that accounts for larger items. The estimate can fall when work grows or a check becomes stale. Priorities can change. The Markdown table stores only current item states. A retired item stays in the plan with a reason and links to any replacements. The main chat checks the full request before reporting 100%.

Install with `codex plugin add komdosh-orchestrate@komdosh-architect` after adding the `komdosh-architect` marketplace.
