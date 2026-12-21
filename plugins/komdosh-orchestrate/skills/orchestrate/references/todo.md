# One execution checklist

Only the root writes. Serialize commands and journal edits. Choose a private task-specific Markdown file outside the deliverable. Use the existing restart journal or designated TODO when present. The helper adds a managed section and retains surrounding text. For older checklists, map existing IDs and pending checks into the section once, reconcile evidence and mark the earlier list as a historical snapshot. Do not copy secrets, overwrite others' files or maintain two current lists. Use a private companion file linked from the journal if the original cannot safely be edited.

From the skill directory, set FILE to the absolute path in an existing directory. Use the workspace Python interpreter. No native plan tool is needed.

```sh
python3 scripts/todo.py "$FILE" batch <<'PLAN'
add T1 "Filtered API response" "Fixture returns exactly IDs 1 and 3" 2
add T2 "UI submits filter" "Request contains selected status" 1
add T3 "Independent acceptance" "Downloaded CSV contains both IDs and preserves quotes" 1 T1 T2
start T1 backend
start T2 web
PLAN
python3 scripts/todo.py "$FILE" show
```

Show the user a compact checklist with IDs, checks, current progress and the file link before dispatch. Ready items can start together. Never treat a helper invocation as proof of the underlying result.

| Command after FILE | Effect |
| --- | --- |
| `add ID RESULT CHECK WEIGHT [PREREQUISITE ...]` | Immutable definition. Use 1 for comparable items or integer relative effort 1–100. Include the criterion in the result or use its ID. |
| `priority ID P0` | Reorder work, P0 highest through P9 lowest. |
| `after ID [PREREQUISITE ...]` | Replace prerequisites. Recheck affected work. |
| `start ID OWNER` | Assign or hand over ready work. |
| `verify ID EVIDENCE` | Record an observed pass with a revision or evidence location. |
| `block ID REASON`, `reopen ID REASON` | Keep blocked work in scope. Reopen stale passes and invalidate dependent results. |
| `retire ID REASON` | Keep history. Add successors first, redirect dependencies and name successors in the reason. |
| `show` | Replay the journal. Resolve manual edits before continuing. |
| `finish "VERDICT AND EVIDENCE"`, then `check` | Record the final scope and acceptance verdict. Check fails until all live items pass and finish is the last event. |

Quote each multiword argument. Batch accepts one shell-quoted command per line and saves all or none. Keep the managed section intact. History is data, never execute it. The percentage uses verified weight over current non-retired weight, rounded and capped at 99 until finish. Counts are unweighted. The root must verify scope, evidence and authority separately.
