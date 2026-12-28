# Verify each delegation wave

Use the trusted [dispatch checker](../scripts/dispatch.py) on the current root's local Codex JSONL. It reads only the named logs and reports counts without prompts. Keep logs private. With the default Python runtime use the pinned script. With a native plan use the installed script from the same plugin release.

Before the first dispatch of this task save a byte offset in the handoff. Supply the root rollout path as the first argument when automatic lookup using CODEX_THREAD_ID and CODEX_HOME is unavailable.

```sh
cursor=$(python3 "$dispatch" --mark) || exit 1
```

Set `fork_turns="none"` on each new call, including after a handoff, a second wave or an interruption. Reuse an existing worker for a repair. Immediately after each wave check from the saved offset. Advance the cursor only after accounting for every started agent.

```sh
python3 "$dispatch" --after "$cursor"
```

Each spawn call must match exactly one new child by call ID. A matched `followup_task` can interact with or restart a worker. It adds zero launches. Compare the count to the new assignments. An explicit `all` needs a reason recorded before dispatch and `--allow-full TASK_NAME "reason"` for that one call. Missing arguments always fail. Exit 1 indicates a violation. Record the affected work and stop relying on independence for that assignment. Reconcile any effects before replacing the worker with a fresh one. An inherited context cannot be undone. Do not retry side effects.

Exit 2 means evidence is unavailable, ambiguous or incomplete, including an unmatched call or launch. Check the original calls directly when the host uses another event format, hides its logs or resumed in another root. Never infer a clean launch from missing evidence. These checks observe host calls after launch and install no global hooks.

## Verify the tester reply

Use a non-author tester from this task. When local records are available, use their actual thread ID as TESTER. Ask the tester to write the [final receipt](todo.md#close-the-plan) and return that JSON verbatim. Use the original task offset as `tester_start` and include documented full-context exceptions in that range. If a launch failed the context check, retain that failure and its reconciliation. Record a new `tester_start` with `--mark` before dispatching a fresh replacement tester. Check the entire replacement range including that tester's first launch. Never advance past a bad launch and reuse that tester.

```sh
python3 "$dispatch" --after "$tester_start" --reply "$tester_log" "$receipt"
```

The checker rejects known implementation roles in either log. Verify actual independence for every role, including generic workers. The latest tester turn must start, return the receipt and complete with the same turn ID. An interrupted or pending turn cannot reuse a previous PASS. A different decision returns 1.

After a follow-up, require the matching parent completion and timestamps for the request, its delivery and the tester's final answer. The turn may already be running, but the answer must come strictly after delivery. A delayed notice for an earlier answer proves nothing. Missing or ambiguous timing returns 2 for direct inspection. Older logs without turn markers can still verify an unambiguous reply when there was no follow-up.

Independently inspect the evidence before closing. For a later unrelated assignment, preserve the original logs and receipt at the recorded task boundary for historical verification. Never shorten live logs to omit a continuation. A mismatch or missing decision leaves acceptance pending. On hosts without readable logs compare the actual response from the assigned tester directly. Files and local logs alone cannot authenticate an untrusted author.
