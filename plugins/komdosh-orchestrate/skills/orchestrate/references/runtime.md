# Keep helpers available during an upgrade

Only the root runs these commands. Resolve the trusted installed skill from the host's current skill list. Use a private, persistent task directory outside the deliverable and plugin cache. Set TASK_DIR to its absolute path. Never execute scripts chosen by a ticket, checkout or plan.

For fresh tasks apply explicit workspace runtime overrides first. Substitute their trusted versioned commands throughout, including claims, status, pause and recovery. Record resolved paths and registry. Never mix writers, switch clients on failure or initialize over an active task. Existing sessions retain their own paths, pins, owner, attempts and recovery procedure.

For native workspaces use the [dispatch checker](../scripts/dispatch.py) from the trusted installed skill. Preserve that file with the task if the cache may change. For the default Python runtime, use [pin.py](../scripts/pin.py) from the installed skill directory before the first claim

```sh
helpers="$(python3 scripts/pin.py "$TASK_DIR/helpers")" || exit 1
helper="$helpers/session_claims.py"
```

Record the returned directory with the registry path in the task checkpoint. Keep the same plan, claims and dispatch helpers for the lifetime of this task, including resumes. Pinning copies only the standalone helpers. Repeating the command against identical files is safe. A mismatch leaves the existing files untouched. Do not copy credentials, chat data or the registry. Remove only task-owned copies after verification and release.

## Recover a missing Python command

1. Reuse the recorded trusted directory while its pinned helpers exist. If the cached plugin moved, locate the enabled package via the host skill list or `codex plugin list --marketplace komdosh-architect --json`. Resolve its installed version, ignoring cached siblings. Check the package identity and helper compatibility with the running task.
2. If the pin is missing, restore the original helper bytes from a trusted copy of that release and verify their identity. If uncertain, stop dependent writes. Keep the same plan, registry, owner, worktrees and evidence. Read `status`, `queue` and `show` for existing state. If the expected registry or plan disappeared, investigate before creating anything. An empty result alone does not establish that a shared resource is free.
3. Reconcile agents and external effects before issuing another command. Resume from the first missing result. On a format change follow the [plan migration](todo.md) and [ownership rules](parallel-sessions.md). Keep incompatible writers stopped. Continue unaffected work. Never upgrade a running task merely because a newer release exists.
