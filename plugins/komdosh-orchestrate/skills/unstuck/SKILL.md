---
name: unstuck
description: Diagnose a stalled or interrupted task and resume authorized work when the user says “you are stuck”, or when a run repeatedly fails or stops making measurable progress.
---

# Recover a stalled task

Stay within the original request, permissions and stopping point. For diagnosis-only requests report the cause and next step without changing state. Keep the existing run and its completed work.

1. Find the last verified result and the specific next result that has stopped advancing. Compare current and earlier signals from relevant workers, logs, processes, queues, CI or rollouts. Check the first failure, expected duration and any pending user decision. Silence alone cannot distinguish a slow job from a dead one.
2. For Orchestrate, the root uses the existing [pinned helpers](../orchestrate/references/runtime.md), plan, registry and owner. Inspect `show`, relevant `status`, `queue` and `timeline` results. Reconcile attempts, worktrees, dirty inputs, jobs and external effects under the [recovery rules](../orchestrate/references/parallel-sessions.md#measure-and-resume). Never take over by age, bypass a queue or start a second writer.
3. Choose the smallest authorized response. At a 20-minute [acceptance review](../orchestrate/SKILL.md#choose-the-next-work), compare the last verified outcome with the next missing observation. Explain the decision even when the correct action is to keep waiting.
   - **Advancing or waiting normally.** Keep one observer. Name the next signal or deadline and advance independent work.
   - **Ready for acceptance.** Collect existing evidence, send the ready scenario to independent QA and close only matching checks. Keep unrelated additions off its dependency path.
   - **Insufficient capacity.** Identify the failed phase and [size the whole group](../orchestrate/references/parallel-sessions.md#fit-work-to-capacity). Defer competing launches. Retry only after confirming the old run stopped and capacity, placement or demand materially changed. Keep readiness probes and required concurrency intact.
   - **Lost observer or uncertain submission.** Read back the target by revision or operation ID. Rejoin a running job or collect its result. Establish that a retry is safe before repeating any side effect.
   - **Failed or abandoned work.** Preserve partial changes. Confirm the old writer has stopped or handed over before reassignment. Correct the cause or change one evidenced condition before retrying. Reopen stale checks and dependents through the root. Reject superseded replies.
   - **Experiment stalled.** Review the observed effect and [recheck feasibility](../orchestrate/references/todo.md#decide-the-next-trial) before any new trial. When the bound rules out useful progress or the trial budget expires, save the finding and redirect to the next measured contributor. Keep the goal open. Revisit only with new evidence or changed inputs.
   - **Repeated reversals or missed windows.** Trace the blocking rule to its owner. Reconsider the [delivery unit](../orchestrate/references/parallel-sessions.md#choose-a-delivery-unit) before extending deadlines or adding exceptions. Correct self-imposed constraints through applicable controls.
   - **Missing authority or external dependency.** Isolate the affected items. Ask only for a necessary decision and continue ready work. A stall grants no permission to kill processes, force changes or skip checks.
4. Verify recovery through an advancing signal or the missing result. Report the cause or remaining uncertainty, action, evidence and next check. If nothing can advance, state the precise blocker. Otherwise continue the original task through its authorized endpoint.
