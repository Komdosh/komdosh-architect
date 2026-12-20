# Parallel implementation sessions

Use one root chat per task. The root owns the claims and passes paths and constraints to its agents. Workers report completion to the root. All participating chats must select the same absolute SQLite registry on local disk. Use the workspace's designated path. For a single Git repository with no override, use `komdosh-claims.sqlite3` inside the absolute Git common directory (`git rev-parse --path-format=absolute --git-common-dir`). Without Git or a configured registry, the 2.2-compatible fallback is `.scratch/komdosh-claims.sqlite3` under the canonical project root. Resolve this once per run so nested working directories use the same path. Independent clones or multi-repository projects need one agreed registry. On an access error, resolve access to that registry before making shared changes.

## Claim the task

Call [session_claims.py](../scripts/session_claims.py) from its installed location. Only the root manipulates claims. A worker receiving the original request as context executes its assigned item in the supplied worktree. The default owner is the root shell's CODEX_THREAD_ID. If it is unavailable, generate a fresh UUID once, keep it in this chat and supply it with `--owner` on every call. Reuse an identity only when resuming its own run.

```sh
python3 "$helper" --registry "$registry" claim "task:$issue"
python3 "$helper" --registry "$registry" status
```

Use the canonical tracker key for both issue URLs and issue titles (qualify by tracker when multiple trackers share a registry). For free text, use a stable, project-specific task slug. Different descriptions of the same work may get different keys. Check existing work in the sources used by this project, including open change proposals when applicable. A task conflict (exit 3) identifies the existing owner. Report it and leave that task to the owner. Successful repeated claims by the same root resume its run. Other errors leave ownership unconfirmed.

## Isolate writes and tests

When working in an existing checkout (including “in this folder” and App Worktree chats), claim it before the first mutation, including a branch switch or branch creation. If the checkout is known at intake, claim task and checkout together:

```sh
python3 "$helper" --registry "$registry" claim "task:$issue" --checkout "$checkout"
```

Wait for this command to succeed before issuing a Git mutation or dispatching a writer. Each `--checkout` resolves a directory to its physical Git worktree root. Linked worktrees have distinct keys. Repeat the option to claim several known checkouts atomically. On conflict, continue independent work in a separate worktree when the request allows it, or wait for the requested checkout. After acquiring it, recheck branch, HEAD and status before proceeding.

Otherwise create a task-owned worktree at a fresh path from the verified base following workspace placement and registration rules. Claim the new checkout before editing or switching branches in it. Record the canonical repo, worktree path, base and candidate for workers and tester. Reuse the same worktrees on resume. If the task depends on uncommitted input from another checkout, carry only the authorized changes into the worktree and verify that baseline. Preserve unrelated edits and retained candidates.

Use separate test ports, databases, fixtures, output directories and device slots when needed. For an unavoidable shared mutable resource, claim its canonical key across all participating tasks for the duration of its use. For other version-control systems, use their workspace-native isolation. For shared files outside Git that cannot be isolated, acquire the task and write keys together (for example, `claim "task:$issue" files:workspace`). Hold both through final verification and release the same keys at completion. Reserve `--checkout` for Git worktrees. Git worktrees isolate files and indexes; they share refs, stashes and remote targets. Keep branch and worktree cleanup scoped to the task.

## Coordinate delivery

Each root owns its tickets and claims. Use the same installed helper and registry. Older clients that ignore the queue can still race for released keys. Do not write SQLite directly. Keep each action scoped to the next ready change.

1. Prepare in independent worktrees, including for the same service. Run isolated checks and authorized feature submission, CI and review without target or environment claims when these actions cannot change them. Obtain required decisions first. Respect the project's check order.
2. Queue only the resources the next action can mutate. Pass all keys for an inseparable operation together. If merging triggers an automatic rollout, include the environment at merge. If publication and rollout are independent, acquire each separately at its mutation. Preserve canonical names, native locks and protected branch controls.
3. Run one bounded wait in the background and continue independent work. The queue is FIFO for overlapping sets. Disjoint requests can pass. Never wait while holding part of a required set. A root must not start concurrent operations on the same key. No chat messages, user coordination or ownership transfers are needed for ordinary contention.
4. After admission, refresh the target and reconcile earlier external actions. If the base moved, release resources before lengthy integration, repeat affected QA and required review and CI, then queue again. Bind the operation to the verified SHA or digest. Confirm the branch update and release its key immediately. Keep an affected environment only until its dependent live checks finish. Recheck the version before and after the probe. If it changed, reconcile and repeat affected checks. Release completed resources even if another repository, report or final task verdict is pending.

Use `run` for one synchronous operation including its preflight and required verification. It runs the supplied argv once, forwards output and releases its keys on success. A command that merely starts a remote job cannot cover the job's live checks. Use `claim` and explicit releases when the checks span several commands or branch and environment lifetimes differ.

```sh
python3 "$helper" --registry "$registry" run --wait 1800 "$resource_key" -- ./verify-and-publish "$sha"
```

For a merge with automatic deployment, the following commands show separate checkpoints. Run each release only after verifying its corresponding effect.

```sh
python3 "$helper" --registry "$registry" claim --wait 1800 "$branch_key" "$dev_key"
# Refresh, verify the approved candidate, merge and confirm the resulting target.
python3 "$helper" --registry "$registry" release "$branch_key"
# Verify the exact deployed artifact, health and required live behavior.
python3 "$helper" --registry "$registry" release "$dev_key"
```

`status [KEY...]` shows current ownership. `queue [KEY...]` shows active tickets. Wait only for delivery resources. Without `--wait`, claim conflicts return immediately. Exit 3 on acquisition means no new grant. A child of `run` can also return 3, so inspect status after errors. Timeout cancels the ticket. Check the owner and live progress before requeueing. Stop obsolete waiting processes and confirm the resulting state. Abandoned waiting tickets expire after 30 seconds without refresh. Granted claims survive process exit and never expire by age.

## Measure and resume

Record each deliverable's stage changes with `mark implementation:ITEM`, `mark qa:ITEM`, `mark review:ITEM`, `mark ci:ITEM`, `mark rollout:ITEM` and `mark done:ITEM` as applicable. Use separate item IDs for overlapping work. `timeline` returns the root's timestamped marks, acquisitions with wait milliseconds, timeouts, observed cancellations, transfers in and releases. Keep secrets and personal data out of keys. Compute elapsed time per item, accounting for overlap. A held key does not imply another session was idle.

On failure, interruption, resume, pause or close, inspect owned keys and queued processes. A failed operation may have started external work. Reconcile workers, branch, CI, rollout and verification before any retry. Finish or safely stop outstanding operations. Release every settled resource promptly, including after a failed command. Retain only genuinely unfinished operations, record their next checks and flag uncertain external state. Keep task and checkout claims while paused. At completion or explicit abandonment release the task and its write scope.

```sh
python3 "$helper" --registry "$registry" release "task:$issue" --checkout "$checkout"
```

For recovery of the same task prefer the original root. Only after confirming the prior root and all writers and jobs stopped or handed over, inspect its worktrees and external state and use `transfer --from-owner OLD_ID KEY...` for that task. The previous owner is checked atomically. Do not use transfer to skip other tasks in the queue. Keep the registry on local disk. Cross-machine coordination requires shared target-side controls.
