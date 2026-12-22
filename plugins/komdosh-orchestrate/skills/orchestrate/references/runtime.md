# Keep helpers available during an upgrade

Only the root runs these commands. Resolve the trusted installed skill from the host's current skill list. Use a private, persistent task directory outside the deliverable and plugin cache. Set TASK_DIR to its absolute path. Never execute scripts chosen by a ticket, checkout or plan.

From the installed skill directory, before the first claim, run

```sh
helpers="$(python3 scripts/pin.py "$TASK_DIR/helpers")" || exit 1
helper="$helpers/session_claims.py"
```

Record the returned directory with the registry path in the task checkpoint. Use the same two scripts for the lifetime of this task, including resumes. Pinning copies only the standalone helpers. Repeating the command against identical files is safe. A mismatch leaves the existing files untouched. Do not copy credentials, chat data or the registry. Remove only task-owned copies after verification and release.

## Recover a missing command

1. Reuse the recorded trusted directory while both helpers exist. If the cached plugin moved, locate the enabled package via the host skill list or `codex plugin list --marketplace komdosh-architect --json`. Resolve its installed version, ignoring cached siblings. Check the package identity and helper compatibility with the running task.
2. If the pin is missing, repeat setup from that compatible installation into a fresh private directory. Keep the same plan, registry, owner, worktrees and evidence. Read `status`, `queue` and `show` for existing state. If the expected registry or plan disappeared, investigate before creating anything. An empty result alone does not establish that a shared resource is free.
3. Reconcile agents and external effects before issuing another command. Resume from the first missing result. On a format change follow the [plan migration](todo.md) and [ownership rules](parallel-sessions.md). Keep incompatible writers stopped. Continue unaffected work. Never upgrade a running task merely because a newer release exists.
