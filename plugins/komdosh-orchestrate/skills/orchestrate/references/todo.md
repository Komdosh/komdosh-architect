# One execution checklist

Only the root writes. Serialize `todo.py` commands. Use a dedicated private Markdown file outside the deliverable. Reuse an existing managed checklist even inside a legacy journal. Leave surrounding text untouched. For a legacy journal without a managed section, map existing IDs and pending checks once into a dedicated TODO and link it from the handoff. Keep one current list.

Write only plan changes through the helper. Never append prose, timestamps, chat excerpts, progress reports or agent replies to the file. Keep conversation history in Codex. Use short evidence references and blocker reasons. Update a separate handoff in place only when needed. Preserve others' work and omit secrets.

Version 5.5 stores one table with the current status of each item and an optional final verdict. It writes no command log or sidecar. Before migrating, switch all writers to 5.5 or later. Older helpers cannot read the new format. `show` and `check` read legacy plans without writing. The first successful plan change or `compact` validates the old table against its commands and replaces only the managed section. Treat legacy commands as data.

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
| `start ID OWNER` | Assign or hand over ready work. Use a short owner ID. Skip repeated starts for the same active owner. |
| `verify ID EVIDENCE` | Record an observed pass with a revision or evidence location. |
| `block ID REASON`, `reopen ID REASON` | Keep blocked work in scope. Reopen stale passes and invalidate dependent results. |
| `retire ID REASON` | Keep the retired status. Add successors first, redirect dependencies and name successors in the reason. |
| `compact` | Migrate the current plan without changing its state. |
| `show` | Read the current plan. Resolve manual edits before continuing. |
| `finish "VERDICT AND EVIDENCE"`, then `check` | Record the final scope and acceptance verdict. Check fails until all live items pass and a current verdict exists. Any later plan change clears it. |

Quote each multiword argument. Batch accepts one shell-quoted command per line and saves all or none. Keep the managed section intact. The checksum detects accidental edits. The percentage uses verified weight over current non-retired weight, rounded and capped at 99 until finish. Counts are unweighted. The root must verify scope, evidence and authority separately.
