# Komdosh Orchestrate

Give the [orchestration skill](skills/orchestrate/SKILL.md) a goal, observable acceptance criteria and a stopping point. The main chat delegates implementation and assigns a separate tester to verify the integrated change.

```text
$komdosh-orchestrate:orchestrate
Add CSV export to the orders page. Split the API and UI work once
the contract is clear. Have a separate tester export filtered orders
and check row count, Unicode and quoted fields. Stop before publishing.
```

## What happens during a run

- The main chat can plan a known change directly and handle a trivial edit itself. A planner investigates uncertain dependencies. The [compact design skill](skills/design/SKILL.md) can resolve a design question without starting an implementation run.
- The main chat shows a TODO list with a check for each result. Independent items start together when capacity allows. Separate worktrees let two chats edit the same service. The [coordination guide](skills/orchestrate/references/parallel-sessions.md) explains when an operation has to wait for a shared resource.
- New assignments usually start with a short brief and links to the original evidence. Repairs go back to the same specialist when available. One agent follows each CI run and shares changes. A changed input reopens affected checks and their dependents.
- The tester checks the final revision. The main chat reports what passed, what failed and what remains unverified. Delivery follows your workspace rules and requires authorization.

For multi-stage work the root uses the [Markdown checklist helper](skills/orchestrate/references/todo.md) before assigning implementation. Every substantive update includes verified progress. The first write with 5.5 removes legacy command history from the managed section. Switch all writers to 5.5 before updating an existing plan. The helper checks dependencies and completion when invoked. It cannot intercept edits or force a chat to load the skill.

## Example plan and update

Suppose the CSV contract is settled and two of three sample orders match the filter.

| TODO | Result and check | Depends on |
| --- | --- | --- |
| T1 | The API exports exactly the two matching order IDs in the fixture. | Ready |
| T2 | Clicking Export sends the selected filter in the UI request test. | Ready |
| T3 | An independent tester downloads the CSV through the UI and parses two matching rows with Unicode and embedded quotes intact. | T1, T2 |

T1 and T2 each verify only their own result. Run the download once both are ready. Other scenarios can proceed independently. At final acceptance, check coverage against the full request and reuse results that still match.

If the tester finds that the browser saves a damaged file, the plan can change.

> About 50% complete, 2 of 4 items verified. T1 and T2 passed. The download lost an embedded quote, so I added T4 to fix the round trip. T3 now waits for T4. I'll repeat the download on the repaired version.

Updates show the verified count alongside an estimate that accounts for larger items. The estimate can fall when work grows or a check becomes stale. Priorities can change. The Markdown table stores only current item states. A retired item stays in the plan with a reason and links to any replacements. The main chat checks the full request before reporting 100%.

Install with `codex plugin add komdosh-orchestrate@komdosh-architect` after adding the `komdosh-architect` marketplace.
