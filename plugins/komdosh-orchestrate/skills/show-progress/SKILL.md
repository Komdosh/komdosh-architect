---
name: show-progress
description: Report the current task's verified progress, percentage, remaining stages, blockers and time estimate. Use for status questions during ongoing work or after a handoff.
---

# Show progress

Answer in the user's language. A status request is read-only. Keep ongoing authorized work running. Do not start a new run, change the plan or launch another watcher to measure it.

1. Identify the requested outcome, latest scope and last reported milestone. Refresh the relevant facts from the current assignments, results and existing job or rollout observer. Compare revisions and timestamps. Say what changed since the previous answer, including any lost progress.
2. In Orchestrate the root runs `show` with the task's [original writer](../orchestrate/references/runtime.md) and existing [plan](../orchestrate/references/todo.md). Report its effort percentage and unweighted verified count separately from demonstrated user capabilities. If evidence no longer matches, label the recorded figure stale, exclude invalid passes and their dependents from the current estimate and tell the root what needs reconciliation. Keep attempt tokens private.
3. Without a plan, use the known checks for the requested outcome. Count each once. For unequal work use defensible relative effort and explain it briefly. Blocked work stays in scope. Count only verified results. When the denominator is unknown, give the observed counts and the missing fact instead of a percentage. Reserve 100% for verified completion, including all required acceptance and delivery.
4. Lead with the rounded percentage and verified count. For multiple stages give a compact table showing stage, verified/total, current evidence or blocker and next check. Distinguish implementation, independent acceptance, delivery and live behavior when relevant. Finish with the next milestone and a remaining time range grounded in observed durations or throughput along the longest dependent path. If timing is uncertain, name the limiting unknown and next useful signal.
