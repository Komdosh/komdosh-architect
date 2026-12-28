# One execution checklist

Only the root writes. Follow the [selected runtime](runtime.md). The default [todo.py](../scripts/todo.py) commands below describe the Python writer. Serialize writes. Use a dedicated private Markdown file outside the deliverable. Reuse an existing managed checklist even inside a legacy journal. Leave surrounding text untouched. For a legacy journal without a managed section, map existing IDs and pending checks once into a dedicated TODO and link it from the handoff. Keep one current list.

Write only plan changes through the helper. Never append prose, timestamps, chat excerpts, progress reports or agent replies to the file. Keep conversation history in Codex. Use short evidence references and blocker reasons. Update a separate handoff in place only when needed. Preserve others' work and omit secrets.

## Change stage or scope

For long or multi-stage work, refresh one short private checkpoint outside the plan. Use this format with any writer, including a pinned earlier version. Update changed facts in place. Link stable details, omit secrets and history, and leave the checklist in its original file.

| Field | Keep just enough to resume |
| --- | --- |
| Change | Previous → current stage, requested scope delta and source, unchanged constraints, decisions, authorized actions and pending approvals |
| Outcomes | End-to-end result per goal, met / unmet / unverified, proof by ID, gap and any stopped hypotheses |
| Run | Existing plan and task key, absolute pinned writer and claims paths, registry, owner, retained keys, active attempts via `show`, outstanding jobs and uncertain effects |
| Inputs | Checkout, base and candidate per repository, dirty and new inputs, original evidence links, what changed and which checks remain valid |
| Next | Remaining outcome IDs, first missing observation, owner, blocker or next check and expected result |
| Long runs | Original scope and additions by ID or range. Per active goal keep the start, last valid acceptance, last reassessment and next signal with times. Retain the last failed admission condition until it changes. |

Check the full request against surviving coverage. Keep independent passes with matching inputs. Reopen stale dependents and add missing checks through the original writer. A handoff alone never transfers claims, migrates a plan or approves delivery. On resume verify these facts read-only before acting.

Keep the original scope boundary across handoffs. Assign each live ID to one group. When replacing an item, carry its scope to its successors and explain the denominator change. Separate new requirements from repairs needed for the original outcome. Keep both in the final verdict. Do not split unfinished work just to claim progress.

Use the time of a verified outcome on the required candidate. Test volume, assignments, scope changes, reopened work and unrelated completions do not reset that clock. On invalidation use the previous surviving acceptance or the goal's start. If timing is unknown, reconcile once now and record the review time. An approaching review only bounds the observer wait. Leave job deadlines and authorization windows intact.

## Decide the next trial

Estimate the maximum removable work on the critical path of the **same slow requests**, accounting for overlap and indirect effects. Never subtract stage percentiles. Use one metric and unit. Compare the latest comparable result to the target in the intended direction. Express the gap as a positive improvement still needed, or zero when met. Default to closing the gap. A smaller minimum needs an evidenced reason a partial step is useful and a route to address the rest. Never relax the target.

Run [trial.py](../scripts/trial.py) from the trusted skill directory before dispatching each trial, or use these same rules directly if unavailable. This stateless calculation never replaces a pinned helper. For example, with p99 at 118 ms against a 100 ms goal and a useful minimum of 5 ms, a ceiling of 4 ms rules out the next trial.

```sh
python3 scripts/trial.py --gap 18 --ceiling 4 --minimum 5 --remaining 1 --stop clear
```

Set a measurable stop rule and finite trial budget up front. Pass the remaining count including this trial. Use `--stop fired` for a triggered rule, `clear` only with evidence, or `unknown` when uncertain. Use `unknown` for missing measurements.

- `TRIAL` (exit 0) allows one bounded comparison on equivalent workloads and outputs. A partial gain cannot close the goal. Charge the attempt at dispatch, reconcile interrupted work and record the result before reassessing.
- `MEASURE` (exit 1) requires a bounded measurement or missing decision first. Invalid arguments (exit 2) require correction. Neither permits tuning.
- `STOP` (exit 1) ends this hypothesis if the budget is spent, the rule fired or the ceiling falls short. Record why and redirect to the next measured contributor. If the gap is zero, verify the outcome independently.

Link the inputs, decision, observed effect, remaining budget and next check in the handoff. Preserve them on reassignment and resume. A successful experiment never substitutes for the outcome check.

## Resume or migrate

Use the [pinned helpers](runtime.md) throughout a task. After interruption run `show` first. Reconcile active assignments, evidence and external effects before any retry.

Version 7 stores a checksummed table, the current final assignment and the accepted receipt's path and SHA-256 digest in the managed section. The tester writes the receipt separately. The writer keeps no command history.

Keep active plans with their original helpers and commands. The v7 Python writer reads v6 plans with their original acceptance rules. A recorded v6 PASS carries no v7 receipt guarantee. For pre-6 plans, `show` and `check` validate the checksum or replay historical commands as data and compare the table. Both flag any old verdict as unconfirmed. Progress is capped at 99% and `check` fails.

Only for an explicitly authorized upgrade of an inactive earlier Python plan, stop older writers, make a private backup and review the old verdict and evidence. Run `python3 "$helpers/todo.py" "$FILE" migrate` separately. No other write is allowed first. Migration replaces only the managed section, drops command history and the previous verdict, keeps item evidence and returns active work to ready. Reopen stale passes, issue fresh assignments for outstanding work and require a new final verdict. Older helpers cannot read v7.

## Plan and assign

Set FILE to the absolute path in an existing directory. Use the workspace Python interpreter.

```sh
python3 "$helpers/todo.py" "$FILE" batch <<'PLAN'
add T1 "Filtered API response" "Fixture returns exactly IDs 1 and 3" 2
add T2 "UI submits filter" "Request contains selected status" 1
add T3 "Independent acceptance" "Downloaded CSV contains both IDs and preserves quotes" 1 T1 T2
start T1 backend
start T2 web
PLAN
python3 "$helpers/todo.py" "$FILE" show
```

Show the user a compact checklist with IDs, checks, current progress and the file link before dispatch. [Choose ready work within capacity](../SKILL.md#choose-the-next-work). Never treat a helper invocation as proof of the underlying result.

Writes print progress, changed IDs, newly unblocked items and stale results or assignments. Each start still active at the end of the batch prints `attempt ID TOKEN`. Send that ID and token with the assignment. Match the returned pair, inputs and evidence before verifying. Never substitute a newer token for a late reply. If a relevant input changes or its impact is uncertain, reopen the affected item before restarting, even for the same owner. Reconcile invalidated dependents against [surviving evidence](verification.md) before scheduling any repeat.

Before invalidating or replacing an assignment, preserve each original report and receipt outside the plan with its candidate, stage and attempt for audit. Keep late replies there too. Use a fresh path for each replacement. A stale PASS, an author's copy or a CI result cannot serve as the independent tester's current verdict.

The table reserves `-` for missing owners and evidence. Supply a named owner for `start` and an evidence reference for `verify`. After migration, reopen any verified item with `-` as evidence and verify it with a current report before final assignment. A lone dash remains a valid item ID.

| Command after FILE | Effect |
| --- | --- |
| `add ID RESULT CHECK WEIGHT [PREREQUISITE ...]` | Immutable definition. Use 1 for comparable items or integer relative effort 1–100. Include the criterion in the result or use its ID. |
| `priority ID P0` | Reorder work, P0 highest through P9 lowest. Priority alone preserves evidence and a valid final verdict. |
| `after ID [PREREQUISITE ...]` | Replace prerequisites. Changing the set invalidates affected assignments and passes. Order is immaterial. |
| `start ID OWNER` | Assign ready work or hand it over to a different owner. Repeating the same active owner returns the existing token. |
| `verify ID TOKEN EVIDENCE` | Record one observed pass for the active attempt. Link evidence for the exact inputs. |
| `block ID REASON`, `reopen ID REASON` | Keep blocked work in scope. Reopen stale passes and invalidate dependent results. |
| `retire ID REASON` | Keep the retired status. Add successors first, redirect dependencies and name successors in the reason. |
| `show` | Read the full plan, including active tokens. Resolve manual edits before continuing. |
| `start-final TESTER CANDIDATE STAGE` | Assign independent acceptance after all live items pass. Every call replaces the previous assignment and verdict with a fresh `attempt FINAL TOKEN`. |
| `finish PASS FILE`, then `check` | Validate the separate [tester receipt](#close-the-plan). Changes to scope, dependencies, assignments or results clear final acceptance and the pending assignment. |

Quote each multiword argument. Batch accepts one shell-quoted command per line and saves all or none. Use separate calls for a new assignment and its verification. Keep the managed section intact. The checksum detects accidental edits. The percentage uses verified weight over current non-retired weight, rounded and capped at 99 until finish. Counts are unweighted. For failed, pending or blocked acceptance, reopen or block affected work. The root must verify scope, evidence and authority separately.

## Close the plan

Keep T3's scenario report as item evidence. Once every live item passes, identify the independent tester, exact candidate and last required stage. Use the tester's actual thread ID where available. A tester who verified T3 may also perform final acceptance. The root and implementation authors cannot.

```sh
python3 "$helpers/todo.py" "$FILE" start-final "$TESTER" "$CANDIDATE" "$STAGE"
```

Send the tester the exact assignment and the 32-character token printed by this command. Resume with `show` to recover the assignment. An ordinary item named FINAL has its own token. Use only the token from `start-final` for the whole task.

Ask the tester to check the full request against the candidate, write a separate UTF-8 JSON file on PASS and return the same JSON as their final answer. Require exactly these seven unique string fields. Replace the sample identities, token and evidence with real values.

```json
{
  "verdict": "PASS",
  "scope": "whole-task",
  "tester": "tester-thread-id",
  "attempt": "0123456789abcdef0123456789abcdef",
  "candidate": "revision-or-artifact-digest",
  "stage": "local",
  "evidence": "T1 returned IDs 1 and 3. T2 sent the selected status. T3 downloaded two rows and preserved quotes. See api.log and download.csv."
}
```

Use a regular local file of at most 1 MiB. Give an absolute path or a path relative to the plan directory. Avoid URIs, `..`, symlinks and hard links. Never reuse or copy an item report. Blank fields and a lone dash are invalid. [Verify the tester reply](dispatch.md#verify-the-tester-reply) against the file, inspect observations by criterion and check the candidate and stage. A file cannot authenticate its author.

With the verified receipt in `acceptance.json` alongside the plan, run the commands in order.

```sh
(
  python3 "$helpers/todo.py" "$FILE" finish PASS acceptance.json || exit "$?"
  python3 "$helpers/todo.py" "$FILE" check || exit "$?"
  printf '%s\n' 'Closure checks passed'
)
```

Keep both results and the failing exit on error. Only record completion or release the task as complete on success. `show` and `check` recheck the file and digest. Missing or changed evidence caps progress at 99% and fails `check`. A successful write clears invalid acceptance. The same unchanged receipt can be submitted again. Use `start-final` for a replacement and reject late replies.
