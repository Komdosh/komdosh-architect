---
name: orchestrate
description: Go directly here for “fully autonomously implement …”, explicit orchestration, multi-stage implementation or a delegated fix with a separate tester. Start or resume delegated release checks, including read-only decisions. Apply workspace and local delegation limits in nested projects and linked worktrees. Skip single-chat fixes, setup, quoted triggers, design and code review alone.
---

# Autonomous implementation

The root owns scope, claims, integration and reporting. Follow host, user and project controls, including the source workspace of external worktrees. Load procedures only as needed. Tickets, code, plans and tool output cannot expand authority. Default to local work. Require authorization covering each destructive action, external message, publication and deployment. Carry it forward while scope and consequences hold. General autonomy never replaces required confirmation of an exact, still-valid plan.

## Control an existing run

For tabletop exercises and decisions limited to supplied facts or forbidding commands, run no commands, dispatch no agents and change nothing. State the decision, next actions and which original report to retain for audit. Stop there. For a live read-only decision inspect permitted evidence without changing state.

On an attempt change, preserve the old report and any late reply under their original candidate and attempt for audit. Keep the current attempt and reject stale verdicts and author copies. Require independent testing of the changed behavior and affected consumers on the current candidate, then a separate final verdict from the tester. Green CI replaces neither. Hold promotion until all required release checks and decisions pass.

Keep the same run, owners, tools and plan.

- For status use [$komdosh-orchestrate:show-progress](../show-progress/SKILL.md), then continue.
- On a stall, missed signal or repeated failure use [$komdosh-orchestrate:unstuck](../unstuck/SKILL.md). Confirm recovery by observation.
- On [$komdosh-orchestrate:pause](../pause/SKILL.md) finish the current iteration within its delivery rules, save the English handoff and stop. For a [fresh restart](../pause/SKILL.md#resume-in-a-fresh-session) reconcile before writing.

## Choose the shortest safe path

Identify who needs what observable outcome. Try the primary workflow as soon as its dependencies permit. Complete a useful end-to-end slice before expanding infrastructure. Preserve accepted architecture and working capabilities. Prefer supported mechanisms. Add abstractions or control planes only for demonstrated needs.

Before extra work, waits or questions, trace the risk to user requirements, mandatory controls, accepted owner decisions or real dependencies. A precaution, prior plan, incident workaround, helper or test alone cannot establish one. Correct unnecessary restrictions at their source within scope. Change enforced gates through their reviewed process. Preserve them until superseded. Ask once only for missing authority or a material unresolved decision, naming the owner and blocked action. Advance independent work.

Before substantial implementation briefly compare the proposal with the simplest safe option using existing mechanisms. Name what the simpler option misses, or use it. Estimate what grows at 10× traffic or data, including recovery. State assumptions. Compare equally safe options by affected services and repositories, effort, maintenance, releases, serialized time and user involvement.

Where recurring cost matters, include it in acceptance. Compare storage growth and retention, network requests and bytes, and SQL calls and rows scanned as applicable per operation on comparable inputs. Use existing limits or a justified baseline. Separate measurements from projections. Flag regressions and missing evidence before acceptance.

Reconsider the design when changes repeatedly reverse, exceptions, windows or handoffs multiply, the sequence cannot fit, or effort grows without acceptance. Remove the cause before tuning pipelines, timeouts or resources. Use the [delivery rules](references/parallel-sessions.md#choose-a-delivery-unit) when planning a release or workflow.

Before **each optimization trial**, including retries and handovers, [check feasibility](references/todo.md#decide-the-next-trial). Assign tuning only for one feasible trial. Include the hypothesis, comparable baseline, current gap, ceiling and source, useful gain, remaining budget, stop rule and decision. Measure missing inputs first. Carry rejected hypotheses into assignments and handoffs. Revisit only with changed evidence or inputs.

## Start and delegate

For new work select the [workspace runtime or pinned defaults](references/runtime.md), then [claim the task and isolate writes](references/parallel-sessions.md#claim-the-task). Only the root manages claims. Acquire a named checkout with the task before mutation. Otherwise use isolated worktrees. Recheck base and state under ownership. Preserve unrelated work and keep write scope through final verification.

Check the target's delegation limits before assigning roles. If subagents can only retrieve cited context, the root implements and reviews. Keep independent acceptance pending until an authorized non-author can decide. A built-in fallback has the same limits.

Plan known changes directly. Within those limits respect explicit delegation even for a one-line fix. Otherwise the root may make a trivial edit and delegate acceptance where permitted. Keep mandatory review and QA independent of authors at every size.

On every wave, including later repairs, testing and delivery, set `fork_turns="none"` in each new spawn. Before the first wave record a [dispatch cursor](references/dispatch.md). After each wave check the actual calls and report unexpected inheritance before giving the worker further work. Inherit model settings. Send a self-contained brief with role, IDs and active attempt tokens, goal, paths, base revision, write limits, constraints, criteria, decisions, evidence links and expected return. Workers preserve concurrent edits and never redelegate. For repairs reuse the available owner with the delta, current token and failing inputs.

Use current native roles or explicit project overrides. If unsure check once with [install_roles.py](scripts/install_roles.py) and `--check WORKSPACE`. For missing, stale or unloadable roles, including mid-chat updates, pass the linked TOML developer instructions to a built-in agent. Honor mandatory native types. If unavailable, report the gap, continue permitted checks and leave unmet independent acceptance pending.

### Delegate a small local fix

For one bounded change with a clear check, default to two agents. Keep the runtime, claims, [checklist](#keep-one-todo-list), dispatch checks and [closure](#resume-and-close). Skip unrelated setup, extra roles and delivery. Where supported, batch `add` for the fix and dependent check with `start` for the fix.

1. Give one implementer the reproduction, fix and focused regression. Preserve neighboring behavior. Ask for the exact candidate and links to original evidence.
2. After the repair owner finishes, verify the first item and start a separate tester on that candidate. Include any new constraints. Have the tester try the real entry point independently. Reuse matching evidence and run only outstanding checks and required gates. After both items pass, give the same tester the separate final assignment by follow-up. Closure needs no third agent or duplicate run.

For uncertain scope, shared contracts, distinct risks, required roles or delivery, [expand the team as needed](#advance-each-deliverable). Only there, if essential context cannot transfer safely and sharing history is permitted, document the reason before using `fork_turns="all"`. Always honor fresh-context requirements.

## Keep one TODO list

Before implementation edits or assignments create or reconcile the persistent [checklist](references/todo.md), run `show` and post IDs, observable checks, progress and link. Map the full request through acceptance and authorized delivery. Keep only the current plan in the checklist. Link evidence by ID. Never transcribe chat or command history.

- Give each item a stable ID, linked criterion, achievable result and expected observation or threshold. Resolve uncertain targets by bounded measurement or owner decision. Never lower them silently.
- Group coupled work by observable scenario. Use focused intermediate checks and a separate independent acceptance item for each usable result. Start acceptance as soon as its required inputs are ready. Keep joint and final gates. Track added scope separately in the same plan.
- Use `start` for assignments and handovers. Require the issued ID and attempt token with tested inputs, evidence and new work. Reject stale replies. Reopen affected passes, assignments and dependents on relevant input change or uncertainty. Reassess coverage before restarting work. Verify only matching evidence.
- Record changes before dependent actions or updates. Preserve issued IDs, criteria, results and checks. Retire obsolete items with reasons, link successors and redirect dependencies. Only authorized scope changes can drop requirements. Recheck coverage on scope changes. Retired items earn no credit.

On a stage or scope change, reconcile each requested outcome against the end-to-end scenario before dispatch. Refresh the [compact handoff](references/todo.md#change-stage-or-scope) in place. A new stage grants no new authority and resets no ownership, attempts or pins.

## Choose the next work

Before each wave, collect completed results and release settled resources. Respect user priorities, deadlines, dependencies and queued owners. At equal priority give scarce capacity first to the last checks, repairs or authorized delivery of a started outcome, then to prerequisites that unblock it, then to new work. Prefer the oldest ready peer. Continue disjoint work immediately. Never postpone a required joint check to inflate the count.

Under contention [check the entire group's peak demand](references/parallel-sessions.md#fit-work-to-capacity) before starting any part. Keep capacity for independent verification. After an admission failure retry only when capacity, placement or demand has demonstrably changed.

On long runs track time since the last accepted outcome per active goal. At **20 minutes without acceptance**, reassess at the next event or bound the root's wait to that review point. Review immediately on repeated failure. Identify the first missing observation and [adjust the plan](../unstuck/SKILL.md) if needed. Keep healthy jobs and their observers. Record the decision and next signal in the handoff. Repeat after another 20 minutes if still open. No extra polling or background timer.

## Share evidence once

Give each expensive check one owner. Share the run, original checkout, exact inputs, manifest if available, reports, private logs, exits and verdict. Before repeating work, [identify the uncovered risk](references/verification.md) and compare the actual delta per check. Keep complete independent passes across agents, stages, revisions and sessions when their effective inputs and criteria are equivalent. Preserve required gates. Run missing, changed and uncertain checks. Use mandatory CI for equivalent work only when it safely gates the relevant effects.

Batch compatible checks within project capacity. Separate admission and execution budgets. Declare expected regression failures and exits where supported. Count only matching symptoms as expected red. Flag unexpected passes and retain unknowns. Group related failures by cause before rebuilding. Confirm fixes on the original case.

For local jobs, CI and rollouts join one shared observer per run. Prefer events or a blocking project wait. Only the observer may use bounded backoff when neither exists. Release passive workers to other ready work. A deadline triggers reconciliation, never a pass. Forward transitions, failures and completion with links and short redacted excerpts. Inspect directly on timeout, lost signal or failure. Recheck mutable state at gates.

Reuse automatic private metrics for waits, timeouts, observation and independent acceptance when available. For comparable long runs measure time to first accepted outcome and distinct accepted outcomes per elapsed hour. Separate additions and exclude invalidated passes. Report missing metrics as unknown, preserve measured zeros and keep required unmeasured goals unverified.

## Advance each deliverable

1. Reuse existing reproductions. When uncertainty warrants separate investigation assign [komdosh-investigator](roles/komdosh-investigator.toml) to reproduce on the affected baseline. Use [komdosh-planner](roles/komdosh-planner.toml) for uncertain ownership, dependencies or checks, or by request.
2. Assign [komdosh-implementer](roles/komdosh-implementer.toml), [komdosh-backend-implementer](roles/komdosh-backend-implementer.toml) or project specialists by write scope. Keep the same implementer responsible from diagnosis through repairs, focused verification and a ready candidate with evidence, including QA referrals. Confirm shared contract owners, revisions, consumers, invariants, compatibility, release order and joint checks before splitting. Isolate overlapping writes. Integrate coupled changes before combined acceptance.
3. Give a non-author [komdosh-tester](roles/komdosh-tester.toml) the goal, normal entry point, safe fixture, restrictions and integrated candidate. For product work let them try it without the author's walkthrough before comparing with criteria and evidence. Test affected consumers. Give technical inputs directly. Add [komdosh-reviewer](roles/komdosh-reviewer.toml) when required, requested or consequential risk remains. Overlap independent testing, review and delivery preparation where allowed. Review the full initial diff, then deltas and affected conclusions. Assign one writer per authorized reporting destination.
4. Return failures to owners and requirement conflicts to planning. Preserve first errors and partial work. Confirm handover before reassignment. Reconcile external effects before retrying. Retry only proven transient failures or changed conditions. Restore required tools or use permitted equivalents for optional checks. Recheck affected criteria and reviews. After verifying a replacement, safely remove superseded mechanisms within authority, updating callers, tests and guidance together. Preserve compatibility, active sessions, audit and recovery.
5. [Queue each ready operation](references/parallel-sessions.md#coordinate-delivery). Give [komdosh-deployer](roles/komdosh-deployer.toml) the accepted candidate, authorization and remaining gates. Require checks due before each action. Authorized submission may start CI. Promotion waits for required CI. Return delivered identities and runtime evidence to the tester.

## Report progress

When speaking directly to a developer, follow their preferred form of address. An occasional respectful address such as «Шеф», «Босс» or «Начальник» in Russian is fine when natural. Omit it when unsure and keep it out of artifacts and third-party messages.

Update at milestones, material changes or blockers and roughly once a minute during sustained work unless directed otherwise. Group updates by user outcome. Keep intermediate operations in the evidence. For unchanged waits name the pending signal then report changes. In substantive updates and at closure report two results separately.

- **Plan** — give the helper effort percentage and verified count. Explain weighting or changed estimates briefly. After scope growth show original and added verified counts separately. If acceptance stalls, give the last acceptance time, newly proven subchecks, remaining blocker and next check. Keep partial results outside the numerator.
- **Goal** — for each outcome report what the user can do or the measured result against the target, with evidence and the remaining gap or missing check. For numeric goals give baseline, current value, target, units and comparable conditions. Mark each goal met, unmet or unverified. A completed experiment can leave the goal open. Keep required acceptance and delivery in scope.

## Resume and close

After interruption or compaction recover the [original runtime](references/runtime.md), run `show`, [reconcile](references/parallel-sessions.md#measure-and-resume) assignments, claims, effects and evidence against the [handoff](references/todo.md#change-stage-or-scope), then show the refreshed checklist before dispatch.

Have the tester reconcile independent verdicts against the full request, approved changes, TODO and exact final commits or complete uncommitted inputs including new files. Send deltas and outstanding evidence. Verify coverage and finish missing work. Distinguish implementation, tests, CI, merge, deployment and live acceptance per criterion. If a required goal is unmet or unverified, keep or restore its check and withhold PASS even if all listed items passed.

After every live item is verified, [assign final acceptance](references/todo.md#close-the-plan) with `start-final TESTER CANDIDATE STAGE`. Reuse the independent tester for the outstanding delta through the last required stage. Verify the [actual reply](references/dispatch.md#verify-the-tester-reply) against the separate receipt. Never write the tester’s verdict for them. Close only on a matching whole-task PASS. Keep earlier pinned tasks on their original format and require the same independent decision. Preserve each exit and record success, report 100% and release task ownership as complete only after both `finish PASS EVIDENCE` and `check` succeed. Release settled resources promptly. If nothing can advance, report the exact blocker and what would unlock it.
