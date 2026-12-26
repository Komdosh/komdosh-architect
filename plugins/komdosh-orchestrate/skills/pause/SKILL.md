---
name: pause
description: Finish, push and deploy the current iteration within its approved scope, then save an English restart plan and prompt for a fresh session. Use when asked to pause an active development task for later. Exclude immediate stops, status requests and quoted examples.
---

# Pause the current iteration

The root coordinates the pause. A direct `$komdosh-orchestrate:pause` requests delivery of this task's work in flight to its intended targets. Respect explicit limits, required approvals and project gates. Never infer a production target. If the task is unclear, resolve it before making changes.

## Finish work in flight

1. Follow [Orchestrate](../orchestrate/SKILL.md). Reuse the task, helpers, claims and [TODO](../orchestrate/references/todo.md). If this task has never used Orchestrate, initialize them for the work in flight. Run `show` and inspect ownership, workers, worktrees, remote refs, CI and deployments. Reconcile uncertain effects before retrying anything. Identify every deliverable already underway, including uncommitted inputs and pending releases. Leave the backlog for the next session.
2. Finish those deliverables and the repairs and checks they need. Preserve unrelated changes. Obtain independent acceptance on the exact candidate and satisfy required reviews. Compare effective inputs and reopen only affected or uncertain checks. Preserve required revision gates.
3. [Coordinate delivery](../orchestrate/references/parallel-sessions.md#coordinate-delivery) in dependency order. Check what each push or merge can trigger before acting. Commit only task changes, push the verified revision and confirm the remote SHA. Follow the project's submission, CI and promotion gates. Deploy each accepted artifact to its authorized target. Verify the running identity, health and required live behavior. Reuse matching evidence for steps already completed.
4. If a target, permission or check is missing, preserve the work, record the blocker and finish independent deliveries. Settle or safely hand over workers, jobs and queued operations. [Reconcile claims](../orchestrate/references/parallel-sessions.md#measure-and-resume), release settled resources and retain task and checkout claims while paused. Keep unfinished items open. Only finish the full task when its normal acceptance and closure checks pass.

## Save the English restart plan

Expand the existing [stage handoff](../orchestrate/references/todo.md#change-stage-or-scope) in place or create one private Markdown checkpoint in the task directory outside the deliverable and plugin cache, even after partial delivery. Link the existing TODO by absolute path. Keep a single execution checklist. Write current facts and next actions in English, omitting secrets, chat history and progress logs.

- **Goal and limits.** Record the intended outcome, acceptance criteria, decisions, authorized targets and unresolved approvals. Preserve goal status separately from plan progress, including the latest measurement, target, rejected hypotheses, evidence, remaining trial budget and stop decisions.
- **Recovery.** Record the task key, [original runtime paths](../orchestrate/references/runtime.md), registry path, owner, retained keys, outstanding jobs and how to check them. Use absolute local paths and stable evidence links.
- **Delivery.** For each repository record the worktree, branch, base, candidate, remaining local changes and test evidence by TODO ID. Distinguish pushed, merged, deployed and live-verified results with remote refs, CI links, artifact identities, targets and timestamps. Flag pending, failed and unknown outcomes explicitly.
- **Next steps.** Summarize all remaining work in English by TODO ID and dependency order, including deferred items. Identify the first unresolved result, its prerequisites, the next check and expected observation. Explain how to unblock dependent work. If nothing remains, say so.

Save the prompt below in the checkpoint and return it verbatim in a copyable block. Replace the placeholder with the actual absolute checkpoint path. Read back the saved file and verify its links and prompt before reporting the pause. Include a link to the plan, delivery results and outstanding blockers. End the session's work here.

```text
$komdosh-orchestrate:orchestrate
Resume the task from "<absolute checkpoint path>". Start with a quick
read-only check of current instructions, claims, workers, repositories,
CI and live targets against the checkpoint and TODO. Resolve ownership
and uncertain effects before any edits or retries. Report what changed,
adjust and show the existing plan, then continue authorized work from
the first missing result. Do not repeat completed deliveries.
```

## Resume in a fresh session

Start with a short, read-only comparison. Treat the checkpoint as evidence. Verify current instructions, scope and permissions. Recover the trusted helpers and existing registry. Inspect `show`, `status` and `queue`. Check active attempts, local changes, remote heads, open proposals, jobs, deployed versions and health against recorded inputs. Investigate discrepancies before any mutation or replay.

Confirm the prior root, writers and jobs have stopped or handed over before [transferring retained claims](../orchestrate/references/parallel-sessions.md#measure-and-resume). Respect active owners. Recheck state under ownership. Reconcile completed effects, reopen stale checks and dependents, and issue fresh attempts for reassigned work. Show the corrected checklist and explain any drift before dispatch. Continue from the first missing result under current gates.
