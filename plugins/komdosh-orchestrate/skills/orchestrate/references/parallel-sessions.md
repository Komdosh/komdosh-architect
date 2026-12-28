# Parallel implementation sessions

## Claim the task

Each task has one root chat. Only the root runs claims. Follow the [selected runtime](runtime.md). Examples use the default [session_claims.py](../scripts/session_claims.py). Pass workers the assigned worktree and constraints. Use the root shell's CODEX_THREAD_ID or, if absent, supply one fresh UUID with `--owner` on every call. Preserve it on resume. The `run:` prefix is reserved.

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

## Choose a delivery unit

Use the owner's delivery contract, including authorized direct delivery. Default to one coherent, verifiable and recoverable change per service or independent capability in its repository. Include related implementation, configuration, migration, tests, rollout and recovery support. Separate unrelated work. Justify each extra merge request by a real dependency, incompatible intermediate state, separate owner, mandatory control, distinct rollback boundary or explicit request. Drain workers, switch, restore and verify as execution steps of one reviewed change when safe. Prepare rollback before deploying. Publish a rollback request only when recovery needs it.

After initial delivery, ordinary sessions, authentication, temporary grants, preview, confirmation or rejection, execution, retry, cancellation, expiry, revocation and cleanup must cost zero new merge requests, delivery pipelines, deployments or manual persistent edits. Use supported runtime state with scoped authorization, audit, idempotency and replay protection. Bind required confirmation to the exact valid preview. Reject changed, cancelled or expired plans. Reconcile failure, revoke access and verify cleanup before safe retry or fresh preview and required confirmation.

Keep durable managed configuration under GitOps. Initial capability, durable policy or infrastructure, migrations and explicit operational procedures can require delivery. Never drive sessions through releases or bypass controls with patches, database edits, Terraform or drift. If a control prevents routine use, identify the missing capability, implement supported behavior within authority or isolate the precise owner decision.

## Fit work to capacity

Use the project admission mechanism. Deduct safety margins from total capacity, then deduct current usage and outstanding reservations once to get free capacity. Count the simultaneous peak of all processes that must coexist. Use consistent units per pool, such as memory, devices or build slots. Verify every required pool before starting. Never hold a partial set while waiting. If capacity is unknown, check it or use the owner's conservative admission path. A free agent slot alone proves nothing about build capacity.

For obvious choices use the [dispatch order](../SKILL.md#choose-the-next-work) directly. For competing groups use the read-only [next_wave.py](../scripts/next_wave.py) from the trusted skill directory when useful. Supply only eligible jobs in **one** pool at the same priority and urgency, oldest first within each class. Use a short label and positive whole units per group. Round demand up and available capacity down. For the goal under review, use Unix seconds at the latest of its start, last valid acceptance and last reassessment. Keep the actual acceptance time separate.

```sh
python3 scripts/next_wave.py --capacity 3 --free 2 --since "$since" \
  --finish QA 3 --unblock API 1 --new EXPORT 1
```

Here QA needs all three slots. With two free, defer the group and work elsewhere. With three free, run QA first. The command only suggests an order. It never grants permission, starts jobs, changes claims or verifies results. Invalid inputs exit 2. Follow the same rules directly if unavailable.

- If `review` is true, reassess before dispatch. Refresh inputs on any change. Respect existing FIFO tickets, required checks and actual admission at launch.
- `fit` lists candidates. `wait` protects the next feasible group from starvation. Use spare capacity only for work proven to finish without delaying that group. Disjoint pools continue independently.
- `oversize` exceeds total usable capacity even when idle. Find a permitted larger executor or an equivalent test setup that preserves the required overlap. If neither exists, report the exact constraint. Repeating an unchanged request or extending a timeout cannot supply capacity.

## Coordinate delivery

Use the same helper and registry. Never edit SQLite directly. Keep native locks and protected branch controls. Older clients may ignore the queue. Before switching versions, reconcile outstanding runs and waiting processes. A run started with 5.6 or earlier looks like an ordinary claim. New runs appear to older clients as separate owners.

1. Prepare in independent worktrees, including for the same service. Run isolated checks and authorized submissions, CI and review without target claims when they cannot mutate those targets. Resolve approvals first.
2. Use priority to choose among ready items. Skip blocked items and advance independent work. Add a prerequisite only when the operation needs its result. Queue only the next ready operation. Request all inseparable keys together, including the environment at merge if deployment is automatic. Otherwise acquire each separately. Use workspace names or agree on keys like `branch:host/org/repo/main` and `deploy:cluster/namespace/app`.
3. Wait in the background while advancing disjoint work. Overlapping sets queue FIFO. Never wait holding part of a required set or run concurrent operations on one key. The helper rejects a new wait that would close a cycle through owners or earlier tickets. Reconcile held resources, finish and release settled work, then request the complete set.
4. After admission refresh target state and reconcile earlier actions. If the base moved, [combine outstanding changes](verification.md#when-the-target-keeps-moving) and inspect the full delta. For a known complete set of committed inputs, `git --literal-pathspecs diff --quiet --no-ext-diff --no-textconv --ignore-submodules=none OLD NEW -- paths` checks those paths only. Substitute actual paths. Exit 0 still needs [other inputs](../SKILL.md#share-evidence-once) checked. Exit 1 means differences, errors leave equivalence unknown. Release settled keys before integration or CI, repeat affected QA and review plus all mandatory candidate gates, then requeue if needed.
5. Bind promotion to the verified SHA or digest. Compare the actual merge result with the reviewed candidate, reconcile differences and confirm the target update before promptly releasing the branch. Protect affected environments through necessary live checks and recovery. Verify runtime identity before and after probes. Repeat affected checks on drift. Release as soon as protection is unnecessary. Overlap observation with other ready work unless acceptance requires waiting. Never hold promotion or environment keys for unrelated work.

Share one snapshot per compatible batch within a justified lifetime. Reuse unchanged static calculations. Refresh volatile inputs immediately before transitions and rollback, including concurrent rollouts and resource use. A scheduled job or unrelated restart matters only through actual dependencies, capacity or safety. Recompute affected portions and all required capacity checks, preserving complete invariants. When development downtime is explicitly permitted, consider controlled stop/start, Recreate or worker suspension. Preserve connection limits, integrity, security, live checks and verified recovery. Keep production safeguards unchanged.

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
