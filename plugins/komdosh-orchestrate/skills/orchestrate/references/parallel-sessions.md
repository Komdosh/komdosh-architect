# Parallel implementation sessions

## Claim the task

Each task has one root chat. Only the root calls [session_claims.py](../scripts/session_claims.py). [Pin the helpers](runtime.md) with `scripts/pin.py` and set `helper="$helpers/session_claims.py"` using the returned directory. Pass workers the assigned worktree and constraints. Use the root shell's CODEX_THREAD_ID or, if absent, supply one fresh UUID with `--owner` on every call. Preserve it on resume. The `run:` prefix is reserved.

Resolve one absolute SQLite path on local disk. Follow the workspace override. For one Git repository default to `komdosh-claims.sqlite3` in `git rev-parse --path-format=absolute --git-common-dir`. Outside Git default to `.scratch/komdosh-claims.sqlite3` under the canonical project root. Independent clones and multi-repository projects need one agreed registry. On access errors restore access before shared writes. Cross-machine coordination requires target-side controls.

Use the same canonical issue ID for URLs and titles, qualified by tracker where needed. For free text choose a stable project-specific slug. Check for existing work and open proposals since descriptions may differ. Use `scope:value` without spaces around the separator. Non-checkout keys are case-folded. Use distinct stable IDs for case-sensitive targets.

```sh
python3 "$helper" --registry "$registry" claim "task:$issue"
```

For a known write scope use the combined claim below instead. On conflict inspect `status` and `queue`. If another root owns the task, report it and leave the work to that owner. Repeating an ordinary `claim` as the same owner resumes it. A key held by `run` blocks the whole request even from the same root. Require successful acquisition before mutation.

## Isolate writes and tests

For an existing checkout, including “in this folder” and App Worktree chats, claim task and checkout together before switching or creating a branch or dispatching writers.

```sh
python3 "$helper" --registry "$registry" claim "task:$issue" --checkout "$checkout"
```

Repeat `--checkout` to acquire multiple worktrees atomically. Use `--checkout DIR` to resolve aliases and subdirectories to physical Git roots. Raw `checkout:` acquisitions require the exact canonical root key so status and release can reuse it literally. Linked worktrees have distinct keys. On checkout conflict use a separate worktree if allowed or defer that checkout. After admission recheck branch, HEAD and status.

Otherwise create a task-owned worktree at a fresh path from the verified base following workspace rules. Claim it before further mutations. Carry only authorized uncommitted inputs and verify that baseline. Record the canonical repository, path, base and candidate. Reuse these worktrees on resume. Worktrees share refs, stashes and remote targets. Keep cleanup task-specific.

Isolate test ports, databases, fixtures, outputs and device slots where possible. Claim unavoidable shared resources only during use. For other version control use native isolation. For shared files outside Git acquire the task and write scope together, e.g. `claim "task:$issue" files:workspace`. Keep task and write scope through final verification.

## Coordinate delivery

Use the same helper and registry. Never edit SQLite directly. Keep native locks and protected branch controls. Older clients may ignore the queue. Before switching versions, reconcile outstanding runs and waiting processes. A run started with 5.6 or earlier looks like an ordinary claim. New runs appear to older clients as separate owners.

1. Prepare in independent worktrees, including for the same service. Run isolated checks and authorized submissions, CI and review without target claims when they cannot mutate those targets. Resolve approvals first.
2. Use priority to choose among ready items. Skip blocked items and advance independent work. Add a prerequisite only when the operation needs its result. Queue only the next ready operation. Request all inseparable keys together, including the environment at merge if deployment is automatic. Otherwise acquire each separately. Use workspace names or agree on keys like `branch:host/org/repo/main` and `deploy:cluster/namespace/app`.
3. Wait in the background while advancing disjoint work. Overlapping sets queue FIFO. Never wait holding part of a required set or run concurrent operations on one key. The helper rejects a new wait that would close a cycle through owners or earlier tickets. Reconcile held resources, finish and release settled work, then request the complete set.
4. After admission refresh the target and reconcile earlier actions. If the base moved, release before lengthy integration, repeat affected QA, review and CI, then requeue. Bind the operation to the verified SHA or digest. Confirm the branch update and release its key immediately. Keep the environment through dependent live checks. Verify the version before and after each probe. On change reconcile and repeat affected checks. Release independently of other deliverables.

Use `run` for one synchronous operation including preflight and verification. It runs the supplied argv once, forwards output and releases on success only if it still owns the entire set. A command starting a remote job cannot cover its live checks.

```sh
python3 "$helper" --registry "$registry" run --wait 1800 "$resource_key" -- ./verify-and-publish "$sha"
```

Use `claim` and explicit releases for multiple commands or different lifetimes.

```sh
python3 "$helper" --registry "$registry" claim --wait 1800 "$branch_key" "$dev_key"
# Refresh, verify the approved candidate, merge and confirm the resulting target.
python3 "$helper" --registry "$registry" release "$branch_key"
# Verify the exact deployed artifact, health and required live behavior.
python3 "$helper" --registry "$registry" release "$dev_key"
```

`status [KEY...]` shows ownership. `queue [KEY...]` shows active tickets. Without `--wait` conflicts return immediately. A positive wait budgets acquisition including registry contention, excluding child runtime. Exit 3 on acquisition means no new grant. A child can also exit 3. Inspect ownership and progress after errors before requeueing. Stop obsolete waiting processes. Timeouts cancel tickets when writable. Abandoned tickets expire after 30 seconds without refresh. Granted claims survive process exit indefinitely.

## Measure and resume

For timing or required checkpoints use `mark implementation:ITEM`, `mark qa:ITEM`, `mark review:ITEM`, `mark ci:ITEM`, `mark rollout:ITEM` and `mark done:ITEM` as applicable. Separate concurrent item IDs. `timeline` returns the root’s marks, wait milliseconds at admission, recorded timeouts, cancellations, transfers in and releases. Keep secrets and personal data out of keys. Account for overlap when measuring elapsed time.

After failure or interruption, on resume and before pausing or closing, inspect claims and queued processes. Reconcile workers, branch, CI, rollout and verification before retrying. Failed commands may have started external work. Finish or safely stop outstanding operations. Release settled resources promptly. Record unfinished work and next checks. Keep task and checkout while paused. At completion or explicit abandonment release both.

```sh
python3 "$helper" --registry "$registry" release "task:$issue" --checkout "$checkout"
```

If paths moved, use exact recorded keys from `status` for release or transfer. Before upgrading reconcile legacy alias keys. Prefer the original root. Only after confirming the old root, writers and jobs stopped or handed over, inspect worktrees and external state and recover the same task with `transfer --from-owner OLD_ID KEY...`. This checks the old owner atomically. Never transfer to skip the queue.

For a failed or interrupted `run`, `status` shows the root in `owner` and the unique operation in `run_owner`. Confirm that the wrapper, child and any external work have stopped or handed over. Even the original root must transfer the retained keys using that exact `run_owner` before it can release them. Keep `--owner` set to the root. For example, after reconciling one settled key, run

```sh
python3 "$helper" --registry "$registry" transfer --from-owner "$run_owner" "$resource_key" &&
python3 "$helper" --registry "$registry" release "$resource_key"
```
