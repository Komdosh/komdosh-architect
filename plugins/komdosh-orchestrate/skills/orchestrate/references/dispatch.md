# Verify each delegation wave

Use the trusted [dispatch checker](../scripts/dispatch.py) on the current root's local Codex JSONL. It reads only the named logs and reports counts without prompts. Keep logs private. With the default Python runtime use the pinned script. With a native plan use the installed script from the same plugin release.

A wave includes at least one `spawn_agent` or `followup_task`. A `send_message` alone does not count. Run `--mark` just before the wave and save the byte offset in the handoff. Supply the root rollout path as the first argument when automatic lookup using CODEX_THREAD_ID and CODEX_HOME is unavailable.

```sh
cursor=$(python3 "$dispatch" --mark) || exit "$?"
```

Keep this task's first mark separately as `tester_start`. Set `fork_turns="none"` on every new spawn, including after a handoff or interruption. Reuse an existing worker for a repair. Check each wave immediately from its own mark. Preserve the checker exit before running other commands. Account for every launch before advancing the cursor.

```sh
python3 "$dispatch" --after "$cursor" || exit "$?"
```

Each spawn call must match exactly one new child by call ID. A matched `followup_task` can interact with or restart a worker. It adds zero launches. Compare the count to the new assignments. An explicit `all` needs a reason recorded before dispatch and `--allow-full TASK_NAME "reason"` for that one call. Missing arguments always fail. Exit 1 indicates a violation. Record the affected work and stop relying on independence for that assignment. Reconcile any effects before replacing the worker with a fresh one. An inherited context cannot be undone. Do not retry side effects.

Exit 2 means evidence is unavailable, ambiguous or incomplete. Check the root log and offset for an empty range. For unmatched calls, inspect the original tool results and reconcile starts, deliveries and effects before advancing the cursor. Keep refused attempts in the record. Retry only missing work after the blocking condition changes. Check calls directly if the host uses another format, hides logs or resumed in another root. Missing evidence cannot establish a clean launch.

## Verify the tester reply

Use a non-author tester launched for this task. When local records are available, use their actual thread ID as TESTER. Ask the tester to write the [final receipt](todo.md#close-the-plan) and return that JSON verbatim. Check from `tester_start` through the final follow-up, including documented full-context exceptions in that range. A follow-up mark alone omits the tester's launch. If the launch is missing, verify both logs and the saved mark. Never reach into an unrelated task or skip a failed launch to reuse that tester. Retain the failure and its reconciliation. For a fresh replacement tester, save a new `tester_start` with `--mark` before spawning them.

```sh
python3 "$dispatch" --after "$tester_start" --reply "$tester_log" "$receipt" || exit "$?"
```

The checker rejects known implementation roles in either log. Verify actual independence for every role, including generic workers. The latest tester turn must start, return the receipt and complete with the same turn ID. An interrupted or pending turn cannot reuse a previous PASS. A different decision returns 1.

After a follow-up, require the matching parent completion and timestamps for the request, its delivery and the tester's final answer. The turn may already be running, but the answer must come strictly after delivery. A delayed notice for an earlier answer proves nothing. Missing or ambiguous timing returns 2 for direct inspection. Older logs without turn markers can still verify an unambiguous reply when there was no follow-up.

Independently inspect the evidence before closing. For a later unrelated assignment, preserve the original logs and receipt at the recorded task boundary for historical verification. Never shorten live logs to omit a continuation. A mismatch or missing decision leaves acceptance pending. On hosts without readable logs compare the actual response from the assigned tester directly. Files and local logs alone cannot authenticate an untrusted author.
