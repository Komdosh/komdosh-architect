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
- Independent tasks can proceed in parallel. Separate worktrees let two chats edit the same service. The [coordination guide](skills/orchestrate/references/parallel-sessions.md) explains when an operation has to wait for a shared resource.
- The tester checks the final revision. The main chat reports what passed, what failed and what remains unverified. Delivery follows your workspace rules and requires authorization.

Install with `codex plugin add komdosh-orchestrate@komdosh-architect` after adding the `komdosh-architect` marketplace.
