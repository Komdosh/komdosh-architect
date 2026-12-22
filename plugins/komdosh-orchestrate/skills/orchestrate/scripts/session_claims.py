#!/usr/bin/env python3
"""Coordinate cooperating local Codex sessions using one workspace registry."""
import argparse
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
from contextlib import closing


class Conflict(Exception):
    """One or more requested keys are held by a different session."""


def checkout_key(directory):
    # A caller such as a Git hook may export repository context for a different checkout.
    env = os.environ.copy()
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR"):
        env.pop(name, None)
    result = subprocess.run(["git", "-C", directory, "rev-parse", "--show-toplevel"],
                            env=env, capture_output=True)
    if result.returncode:
        raise ValueError(f"Cannot resolve checkout {directory}: {os.fsdecode(result.stderr).strip()}")
    root = Path(os.fsdecode(result.stdout).removesuffix("\n")).resolve(strict=True)
    return f"checkout:{os.path.normcase(root)}"


def normalize_key(key, acquiring):
    scope, _, value = key.lstrip().partition(":")
    if acquiring and (scope != scope.strip() or value != value.lstrip()):
        raise ValueError("Do not put spaces around the scope separator.")
    if scope.casefold() == "checkout":
        # Two worktree paths may differ only by case on a case-sensitive filesystem.
        literal = "checkout:" + value
        if acquiring and value and checkout_key(value) != literal:
            raise ValueError("Use --checkout DIR for aliases and subdirectories, or supply the exact checkout key.")
        return literal
    return key.strip().casefold()


# Only waiting processes refresh tickets. An acquired claim never expires.
TICKET_TTL = 30
RUN_PREFIX = "run:"


def root_owner(holder):
    return holder.split(":", 2)[-1] if holder.startswith(RUN_PREFIX) else holder


def inspect_registry(db, action, keys, owner):
    db.execute("BEGIN")
    tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if action == "queue":
        if "waiters" not in tables:
            return []
        rows = db.execute("SELECT ticket, owner, resources, since FROM waiters "
                          "WHERE heartbeat >= ? ORDER BY ticket", (time.time() - TICKET_TTL,))
        return [dict(ticket=t, owner=o, keys=json.loads(k), since=s) for t, o, k, s in rows
                if not keys or set(keys).intersection(json.loads(k))]
    if action == "timeline":
        if "events" not in tables:
            return []
        rows = db.execute("SELECT at, action, resources, wait_ms FROM events WHERE owner=? ORDER BY rowid",
                          (owner,))
        return [dict(at=t, action=a, keys=json.loads(k), wait_ms=w) for t, a, k, w in rows]
    if "claims" not in tables:
        return []
    claims = []
    for key, holder, since in db.execute("SELECT key, owner, since FROM claims ORDER BY key"):
        if not keys or key in keys:
            row = dict(key=key, owner=root_owner(holder), since=since)
            if holder.startswith(RUN_PREFIX):
                row["run_owner"] = holder
            claims.append(row)
    return claims


def blockers(db, keys, holders, owner, action, previous, ticket):
    if action == "transfer" or (action == "release" and previous):
        return {k: holders.get(k) for k in keys if holders.get(k) != previous}
    conflicts = {k: o for k, o in holders.items() if o != owner or action == "run"}
    if action != "release":
        # Even a nonblocking request must respect earlier overlapping tickets.
        for number, other, requested in db.execute("SELECT ticket, owner, resources FROM waiters ORDER BY ticket"):
            if number == ticket:
                break
            for key in set(keys).intersection(json.loads(requested)):
                if key not in holders:
                    conflicts.setdefault(key, other)
    return conflicts


def check_cycle(db, owner, keys):
    # Each key depends on its holder, then on earlier waiters in ticket order.
    tail = {key: root_owner(holder) for key, holder in db.execute("SELECT key, owner FROM claims")}
    dependencies = {}
    for other, resources in db.execute("SELECT owner, resources FROM waiters ORDER BY ticket"):
        for key in json.loads(resources):
            if key in tail:
                dependencies.setdefault(other, set()).add(tail[key])
            tail[key] = other
    pending = {tail[key] for key in keys if key in tail}
    seen = set()
    while pending:
        other = pending.pop()
        if other == owner:
            raise Conflict("Wait cycle. Reconcile held resources and request the required set together.")
        seen.add(other)
        pending.update(dependencies.get(other, set()) - seen)


def mutate(db, action, keys, owner, previous, wait, start):
    # Older clients compare claims.owner literally, so even they cannot resume this run as the root.
    holder = f"{RUN_PREFIX}{os.urandom(16).hex()}:{owner}" if action == "run" else owner
    ticket = None
    delay = .05
    outcome = "cancelled"
    resources = json.dumps(keys)
    params = ",".join("?" for _ in keys)
    try:
        while True:
            with db:
                if wait:
                    budget = max(0, min(15, wait - (time.monotonic() - start)))
                    db.execute(f"PRAGMA busy_timeout={int(budget * 1000)}")
                db.execute("BEGIN IMMEDIATE")
                now = time.time()
                elapsed = time.monotonic() - start
                db.execute("DELETE FROM waiters WHERE heartbeat < ?", (now - TICKET_TTL,))
                holders = dict(db.execute(f"SELECT key, owner FROM claims WHERE key IN ({params})", keys))
                conflicts = blockers(db, keys, holders, owner, action, previous, ticket)
                if ticket is not None:
                    if not db.execute("UPDATE waiters SET heartbeat=? WHERE ticket=?", (now, ticket)).rowcount:
                        raise Conflict("Waiting ticket expired. Recheck state before retrying.")
                if wait and elapsed >= wait:
                    outcome = "timeout"
                    raise Conflict("Timed out waiting for " + resources)
                if not conflicts:
                    if action == "release":
                        db.executemany("DELETE FROM claims WHERE key=? AND owner=?",
                                       [(k, previous or owner) for k in keys])
                    elif action == "transfer":
                        db.executemany("UPDATE claims SET owner=?, since=? WHERE key=? AND owner=?",
                                       [(owner, int(now), k, previous) for k in keys])
                    else:
                        db.executemany("INSERT OR IGNORE INTO claims VALUES (?, ?, ?)",
                                       [(k, holder, int(now)) for k in keys])
                    if ticket is not None:
                        db.execute("DELETE FROM waiters WHERE ticket=?", (ticket,))
                    db.execute("INSERT INTO events VALUES (?, ?, ?, ?, ?)",
                               (now, owner, action, resources, round(elapsed * 1000)))
                    result = dict(action=action, owner=owner, keys=keys)
                    if action == "run":
                        result["run_owner"] = holder
                    return result
                if not wait or any(root_owner(o) == owner for o in holders.values()):
                    raise Conflict(json.dumps(conflicts))
                if ticket is None:
                    check_cycle(db, owner, keys)
                    ticket = db.execute("INSERT INTO waiters(owner, resources, since, heartbeat) "
                                        "VALUES (?, ?, ?, ?)", (owner, resources, now, now)).lastrowid
            remaining = max(0, wait - (time.monotonic() - start))
            time.sleep(min(delay, remaining, max(.02, remaining / 4)))
            delay = min(1, delay * 2)
    except BaseException:
        if ticket is not None or outcome == "timeout":
            with db:
                if time.monotonic() - start >= wait:
                    db.execute("PRAGMA busy_timeout=0")
                db.execute("DELETE FROM waiters WHERE ticket=?", (ticket,))
                db.execute("INSERT INTO events VALUES (?, ?, ?, ?, ?)",
                           (time.time(), owner, outcome, resources, round((time.monotonic() - start) * 1000)))
        raise


def coordinate(registry, action, keys, owner, previous=None, wait=0, checkouts=()):
    start = time.monotonic()
    if not registry.is_absolute():
        raise ValueError("The registry path must be absolute and shared by all sessions.")
    normalized = {normalize_key(key, action in ("claim", "run")) for key in keys}
    keys = sorted(normalized.union(checkout_key(directory) for directory in checkouts))
    if any(not key or ":" not in key or not all(key.split(":", 1)) for key in keys):
        raise ValueError("Use scoped keys such as task:issue-123 or resource:name.")
    if action not in ("status", "queue") and not (owner or "").strip():
        raise ValueError("Supply the root session identity.")
    if owner and owner.startswith(RUN_PREFIX):
        raise ValueError("Reserved run identity. Use the root identity and transfer --from-owner after reconciliation.")
    if action in ("status", "queue", "timeline"):
        if not registry.exists():
            return []
        with closing(sqlite3.connect(registry.as_uri() + "?mode=ro", uri=True, timeout=15)) as db:
            return inspect_registry(db, action, keys, owner)
    if not keys or wait < 0:
        raise ValueError("Supply resource keys and a nonnegative wait.")
    if action == "transfer" and (not (previous or "").strip() or previous == owner):
        raise ValueError("Transfer requires a distinct previous owner.")
    registry.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(registry, timeout=min(wait or 15, 15))) as db:
        db.execute("CREATE TABLE IF NOT EXISTS claims "
                   "(key TEXT PRIMARY KEY, owner TEXT NOT NULL, since INTEGER NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS waiters "
                   "(ticket INTEGER PRIMARY KEY AUTOINCREMENT, owner TEXT, resources TEXT, since REAL, heartbeat REAL)")
        db.execute("CREATE TABLE IF NOT EXISTS events "
                   "(at REAL, owner TEXT, action TEXT, resources TEXT, wait_ms INTEGER)")
        if action == "mark":
            with db:
                db.execute("INSERT INTO events VALUES (?, ?, ?, ?, 0)", (time.time(), owner, action, json.dumps(keys)))
            return dict(action=action, owner=owner, keys=keys)
        return mutate(db, action, keys, owner, previous, wait, start)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--owner", default=os.environ.get("CODEX_THREAD_ID"),
                        help="root chat ID (defaults to CODEX_THREAD_ID)")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("timeline").set_defaults(keys=[], checkout=[])
    for name in ("claim", "run", "release", "status", "queue", "transfer", "mark"):
        sub = actions.add_parser(name)
        sub.add_argument("keys", nargs="*")
        sub.add_argument("--checkout", type=Path, action="append", default=[], metavar="DIR",
                         help="include the Git worktree containing DIR (repeatable)")
        if name == "transfer":
            sub.add_argument("--from-owner", required=True)
        if name in ("claim", "run"):
            sub.add_argument("--wait", type=int, default=0, metavar="SECONDS",
                             help="queue for overlapping resources until this deadline")
    argv = sys.argv[1:]
    split = argv.index("--") if "--" in argv and "run" in argv else len(argv)
    args = parser.parse_args(argv[:split])
    command = argv[split + 1:]
    if (args.action == "run") != bool(command):
        parser.error("Use run KEY... -- COMMAND [ARG...] for a scoped operation.")
    try:
        wait = getattr(args, "wait", 0)
        start = time.monotonic()
        try:
            result = coordinate(args.registry, args.action, args.keys, args.owner,
                                getattr(args, "from_owner", None), wait, args.checkout)
        except sqlite3.OperationalError as exc:
            if wait and str(exc) == "database is locked":
                raise Conflict("Registry locked. Reconcile ownership before retrying.") from exc
            raise
        if command:
            keys = result["keys"]

            def release_run():
                coordinate(args.registry, "release", keys, args.owner, previous=result["run_owner"])

            # A reader can delay commit after admission. Only run acquires exclusively new keys.
            if wait and time.monotonic() - start >= wait:
                release_run()
                raise Conflict("Timed out before starting the command.")
            try:
                code = subprocess.run(command).returncode
            except OSError:
                release_run()
                raise
            if code:
                print("Operation failed. Claims retained for reconciliation: " + json.dumps(keys), file=sys.stderr)
                return code if code > 0 else 128 - code
            release_run()
            return 0
    except Conflict as exc:
        print(f"Claim conflict: {exc}", file=sys.stderr)
        return 3
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
