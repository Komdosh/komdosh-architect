"""Subprocess tests for competing roots on one local registry."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
import json
import os
import sqlite3
import time
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch


SCRIPT = (Path(__file__).resolve().parents[1] / "plugins/komdosh-orchestrate/skills"
          / "orchestrate/scripts/session_claims.py")


class SessionClaimTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.registry = Path(tmp.name) / "shared/claims.sqlite3"

    def request(self, owner, *args):
        return subprocess.run([sys.executable, SCRIPT, "--registry", self.registry, *args],
                              env={**os.environ, "CODEX_THREAD_ID": owner},
                              capture_output=True, text=True, timeout=30)

    def owners(self):
        result = self.request("observer", "status")
        self.assertEqual(result.returncode, 0, result.stderr)
        return {r["key"]: r["owner"] for r in json.loads(result.stdout)}

    def run_owner(self, key):
        return json.loads(self.request("observer", "status", key).stdout)[0]["run_owner"]

    def race(self, keys):
        barrier = threading.Barrier(len(keys))

        def compete(pair):
            index, key = pair
            barrier.wait(timeout=10)
            return self.request(str(index), "claim", key).returncode

        with ThreadPoolExecutor(max_workers=len(keys)) as pool:
            return list(pool.map(compete, enumerate(keys)))

    def test_idle_status_and_parallel_distinct_tasks(self):
        self.assertEqual(self.owners(), {})
        self.assertFalse(self.registry.parent.exists())
        self.assertEqual(self.race([f"task:T-{i}" for i in range(8)]), [0] * 8)
        self.assertEqual(len(self.owners()), 8)

    def test_duplicate_task_has_one_winner_and_resumes(self):
        results = self.race(["task:Issue-1", "task:ISSUE-1"] * 4)
        self.assertCountEqual(results, [0] + [3] * 7)
        winner = self.owners()["task:issue-1"]
        self.assertEqual(self.request(winner, "claim", "task:Issue-1").returncode, 0)
        self.assertEqual(self.request("other", "release", "task:Issue-1").returncode, 3)
        self.assertEqual(self.owners(), {"task:issue-1": winner})

    def test_checkout_is_claimed_before_switch_and_linked_worktrees_are_independent(self):
        root = self.registry.parent.parent
        checkout = root / "Project A"
        linked = root / "linked"
        alias = root / "alias"
        subprocess.run(["git", "init", "-q", "-b", "main", checkout], check=True)
        git = ["git", "-C", checkout]
        subprocess.run([*git, "-c", "user.name=Test", "-c", "user.email=test@example.com",
                        "-c", "commit.gpgSign=false", "commit", "-qm", "base", "--allow-empty"], check=True)
        subprocess.run([*git, "worktree", "add", "-q", "--detach", linked], check=True)
        try:
            alias.symlink_to(checkout, target_is_directory=True)
        except OSError:
            alias = checkout
        (checkout / "subdir").mkdir()

        first = self.request("one", "claim", "task:A", "--checkout", checkout)
        self.assertEqual(first.returncode, 0, first.stderr)
        raw = self.request("two", "claim", f"checkout:{alias / 'subdir'}")
        self.assertEqual(raw.returncode, 1, raw.stderr)
        self.assertIn("--checkout", raw.stderr)
        key = next(k for k in self.owners() if k.startswith("checkout:"))
        self.assertEqual(self.request("two", "claim", key).returncode, 3)

        def guarded_switch():
            claim = self.request("two", "claim", "task:B", "--checkout", alias / "subdir")
            if claim.returncode:
                return claim
            return subprocess.run([*git, "switch", "-qc", "task-b"], capture_output=True, text=True)

        second = guarded_switch()
        self.assertEqual(second.returncode, 3, second.stderr)
        self.assertNotIn("task:b", self.owners())
        self.assertEqual(subprocess.check_output([*git, "branch", "--show-current"], text=True).strip(), "main")
        with patch.dict(os.environ, {"GIT_DIR": str(checkout / ".git"), "GIT_WORK_TREE": str(checkout)}):
            independent = self.request("two", "claim", "task:B", "--checkout", linked)
        self.assertEqual(independent.returncode, 0, independent.stderr)
        self.assertEqual(self.request("one", "release", "--checkout", alias).returncode, 0)
        switched = guarded_switch()
        self.assertEqual(switched.returncode, 0, switched.stderr)
        self.assertEqual(subprocess.check_output([*git, "branch", "--show-current"], text=True).strip(), "task-b")

    def test_invalid_checkout_cannot_claim_the_task(self):
        result = self.request("one", "claim", "task:A", "--checkout", self.registry)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(self.owners(), {})

    def test_literal_release_is_safe_after_a_checkout_moves(self):
        root = self.registry.parent.parent
        checkout = root / "repo"
        subprocess.run(["git", "init", "-q", checkout], check=True)
        old = json.loads(self.request("one", "claim", "--checkout", checkout).stdout)["keys"][0]
        self.assertEqual(self.request("one", "release", old).returncode, 0)
        self.assertEqual(self.request("one", "claim", old).returncode, 0)
        self.assertEqual(json.loads(self.request("one", "status", old).stdout)[0]["key"], old)
        checkout.rename(root / "moved")
        subprocess.run(["git", "init", "-q", root], check=True)
        checkout.mkdir()
        current = json.loads(self.request("one", "claim", "--checkout", root).stdout)["keys"][0]
        self.assertEqual(self.request("one", "release", old).returncode, 0)
        self.assertEqual(self.owners(), {current: "one"})

    def test_shared_delivery_claim_is_all_or_nothing(self):
        self.request("one", "claim", "task:A", "dev:app")
        self.request("two", "claim", "task:B")
        result = self.request("two", "claim", "promote:repo/main", "dev:app")
        self.assertEqual(result.returncode, 3)
        self.assertEqual(self.owners(), {"task:a": "one", "task:b": "two", "dev:app": "one"})
        self.request("one", "release", "dev:app")
        self.assertEqual(self.request("two", "claim", "promote:repo/main", "dev:app").returncode, 0)
        self.assertEqual(self.owners()["dev:app"], "two")

    def test_transfer_requires_exact_owner_of_all_keys(self):
        self.request("old", "claim", "task:A", "dev:app")
        result = self.request("new", "transfer", "--from-owner", "old", "task:A", "dev:other")
        self.assertEqual(result.returncode, 3)
        self.assertEqual(self.owners()["task:a"], "old")
        self.assertEqual(self.request("new", "transfer", "--from-owner", "old",
                                      "task:A", "dev:app").returncode, 0)
        self.assertEqual(self.request("old", "release", "task:A").returncode, 3)
        self.assertEqual(self.owners(), {"task:a": "new", "dev:app": "new"})

    def test_blank_transfer_provenance_preserves_registry(self):
        for existing in (False, True):
            with self.subTest(existing=existing):
                if existing:
                    self.assertEqual(self.request("one", "claim", "task:A").returncode, 0)
                before = self.owners()
                result = self.request("two", "transfer", "--from-owner", "   ", "task:A")
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(self.registry.exists(), existing)
                self.assertEqual(self.owners(), before)

    def test_missing_identity_is_not_an_owner(self):
        for owner in ("", "   "):
            with self.subTest(owner=owner):
                self.assertEqual(self.request(owner, "claim", "task:A").returncode, 1)
        self.assertFalse(self.registry.exists())

    def waiter(self, owner, *keys, wait=15):
        proc = subprocess.Popen([sys.executable, SCRIPT, "--registry", self.registry, "--owner",
                                 owner, "claim", "--wait", str(wait), *keys],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(proc.communicate)
        self.addCleanup(proc.kill)
        for _ in range(50):
            queue = self.request("observer", "queue")
            self.assertEqual(queue.returncode, 0, queue.stderr)
            if owner in [r["owner"] for r in json.loads(queue.stdout)]:
                return proc
            time.sleep(.05)
        self.fail("waiter did not register")

    def test_fifo_across_sets_without_blocking_disjoint_work(self):
        self.request("first", "claim", "dev:a")
        second = self.waiter("second", "dev:a", "promote:b")
        third = self.waiter("third", "promote:b")
        self.assertEqual(self.request("late", "claim", "promote:b").returncode, 3)
        self.assertEqual(self.request("free", "claim", "dev:c").returncode, 0)
        self.assertEqual(self.owners(), {"dev:a": "first", "dev:c": "free"})
        self.request("first", "release", "dev:a")
        self.assertEqual(second.wait(timeout=5), 0)
        self.assertEqual(self.owners()["promote:b"], "second")
        self.assertIsNone(third.poll())
        self.request("second", "release", "promote:b")
        self.assertEqual(third.wait(timeout=5), 0)
        self.assertEqual(self.owners()["promote:b"], "third")

    def test_short_wait_can_acquire_before_timeout(self):
        self.request("first", "claim", "dev:a")
        waiting = self.waiter("second", "dev:a", wait=1)
        self.request("first", "release", "dev:a")
        self.assertEqual(waiting.wait(timeout=3), 0)
        self.assertEqual(self.owners(), {"dev:a": "second"})

    def test_timeout_removes_ticket_and_preserves_existing_owner(self):
        self.request("first", "claim", "dev:a")
        result = self.request("second", "claim", "--wait", "1", "dev:a", "promote:b")
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertEqual(self.owners(), {"dev:a": "first"})
        self.assertEqual(json.loads(self.request("observer", "queue").stdout), [])
        events = json.loads(self.request("second", "timeline").stdout)
        self.assertEqual([r["action"] for r in events], ["timeout"])
        self.assertGreaterEqual(events[0]["wait_ms"], 1000)
        self.assertEqual(self.request("third", "claim", "promote:b").returncode, 0)

    def test_scoped_run_releases_only_its_keys_and_records_time(self):
        self.request("one", "claim", "task:a")
        self.request("one", "mark", "qa:a")
        result = self.request("one", "run", "dev:a", "--", sys.executable, "-c", "print(42)")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "42")
        self.assertEqual(self.owners(), {"task:a": "one"})
        events = json.loads(self.request("one", "timeline").stdout)
        self.assertEqual([r["action"] for r in events], ["claim", "mark", "run", "release"])
        self.assertGreaterEqual(events[2]["wait_ms"], 0)
        self.assertEqual(self.request("one", "run", "task:a", "--", sys.executable, "-c", "pass").returncode, 3)
        self.assertEqual(self.owners(), {"task:a": "one"})

    def test_uncertain_failure_never_unlocks_an_unverified_operation(self):
        result = self.request("one", "run", "dev:a", "--", sys.executable, "-c", "exit(7)")
        self.assertEqual(result.returncode, 7)
        self.assertEqual(self.owners(), {"dev:a": "one"})
        self.assertEqual(self.request("two", "claim", "dev:a").returncode, 3)
        self.assertEqual(self.request("one", "claim", "dev:a").returncode, 3)
        holder = self.run_owner("dev:a")
        self.assertEqual(self.request("two", "transfer", "--from-owner", holder, "dev:a").returncode, 0)
        self.assertEqual(self.owners(), {"dev:a": "two"})

    def test_dead_waiter_loses_place_but_legacy_claim_never_expires(self):
        self.registry.parent.mkdir()
        with closing(sqlite3.connect(self.registry)) as db, db:
            db.execute("CREATE TABLE claims (key TEXT PRIMARY KEY, owner TEXT NOT NULL, since INTEGER NOT NULL)")
            db.execute("INSERT INTO claims VALUES ('dev:a', 'old', 1)")
        self.assertEqual(self.owners(), {"dev:a": "old"})
        waiting = self.waiter("cancelled", "dev:a", "dev:b")
        waiting.kill()
        waiting.wait(timeout=5)
        with closing(sqlite3.connect(self.registry)) as db, db:
            db.execute("UPDATE waiters SET heartbeat=1")
        self.assertEqual(self.request("new", "claim", "dev:b").returncode, 0)
        self.assertEqual(self.owners(), {"dev:a": "old", "dev:b": "new"})

    def test_scoped_run_never_executes_on_conflict_or_leaks_on_missing_command(self):
        self.request("one", "claim", "dev:a")
        marker = self.registry.parent / "marker"
        command = [sys.executable, "-c", "import pathlib,sys; pathlib.Path(sys.argv[1]).touch()", marker]
        self.assertEqual(self.request("two", "run", "dev:a", "dev:b", "--", *command).returncode, 3)
        self.assertFalse(marker.exists())
        self.assertEqual(self.request("two", "run", "dev:b", "--", marker).returncode, 1)
        self.assertEqual(self.owners(), {"dev:a": "one"})

    def test_queue_does_not_wait_with_a_partial_claim(self):
        self.request("one", "claim", "dev:a")
        self.request("two", "claim", "dev:b")
        result = self.request("one", "claim", "--wait", "60", "dev:a", "dev:b")
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertEqual(self.owners(), {"dev:a": "one", "dev:b": "two"})

    def test_bad_scope_spacing_cannot_create_a_second_key(self):
        for key in ("dev: target", "dev :target", "checkout:"):
            self.assertEqual(self.request("one", "claim", key).returncode, 1)
        self.assertFalse(self.registry.exists())

    def test_queue_filter_retains_only_intersecting_tickets(self):
        self.request("first", "claim", "dev:a", "dev:b")
        self.waiter("second", "dev:a", "branch:main")
        self.waiter("third", "dev:b")
        filtered = json.loads(self.request("observer", "queue", "DEV:A").stdout)
        all_waiters = json.loads(self.request("observer", "queue").stdout)
        self.assertEqual([w["owner"] for w in all_waiters], ["second", "third"])
        self.assertEqual(filtered, all_waiters[:1])

    def test_queue_rejects_a_cycle_through_an_earlier_ticket(self):
        self.request("first", "claim", "dev:a")
        self.waiter("second", "dev:a", "branch:main")
        result = self.request("first", "claim", "--wait", "2", "branch:main")
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn("cycle", result.stderr)
        self.assertEqual(self.owners(), {"dev:a": "first"})

    def test_queue_rejects_a_cycle_through_other_owners(self):
        for owner in "abc":
            self.request(owner, "claim", "dev:" + owner)
        self.waiter("b", "dev:c")
        self.waiter("a", "dev:b")
        result = self.request("c", "claim", "--wait", "2", "dev:a")
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn("cycle", result.stderr)
        self.assertEqual(self.request("c", "claim", "dev:d").returncode, 0)

    def start_run(self, marker, code, *args):
        return subprocess.Popen([sys.executable, SCRIPT, "--registry", self.registry, "--owner",
                                 "runner", "run", *args, "dev:b", "--", sys.executable, "-c",
                                 "import pathlib,sys; pathlib.Path(sys.argv[1]).touch();" + code,
                                 marker], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True)

    def test_registry_lock_cannot_admit_run_after_deadline(self):
        self.request("one", "claim", "dev:a")
        marker = self.registry.parent / "late"
        for mode in ("BEGIN EXCLUSIVE", "BEGIN"):
            with self.subTest(mode=mode), closing(sqlite3.connect(self.registry)) as db, db:
                db.execute(mode)
                db.execute("SELECT * FROM claims").fetchall()
                with self.start_run(marker, "", "--wait", "1") as proc:
                    try:
                        proc.wait(timeout=3)
                    finally:
                        db.rollback()
                    self.assertEqual(proc.returncode, 3, proc.stderr.read())
                self.assertFalse(marker.exists())
                self.assertEqual(self.owners(), {"dev:a": "one"})

    @contextmanager
    def held_run(self, *keys):
        marker = self.registry.parent / "child"
        with self.start_run(marker, "sys.stdin.read()", *keys) as proc:
            for _ in range(100):
                if marker.exists():
                    break
                time.sleep(.05)
            try:
                self.assertTrue(marker.exists())
                yield proc
            finally:
                proc.communicate(timeout=5)

    def test_same_root_cannot_resume_a_scoped_run_or_claim_part_of_a_set(self):
        with self.held_run() as proc:
            result = self.request("runner", "claim", "--wait", "2", "dev:b", "branch:main")
            self.assertEqual(result.returncode, 3, result.stdout)
            self.assertEqual(self.owners(), {"dev:b": "runner"})
            self.assertEqual(self.request("runner", "release", "dev:b").returncode, 3)
            self.assertEqual(self.request("other", "transfer", "--from-owner", "runner", "dev:b").returncode, 3)
            self.assertEqual(json.loads(self.request("runner", "queue").stdout), [])
            self.assertIsNone(proc.poll())
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(self.request("runner", "claim", "dev:b", "branch:main").returncode, 0)
        self.assertEqual(self.request("other", "claim", "dev:b").returncode, 3)

    def test_run_participates_in_root_wait_cycles(self):
        with self.held_run():
            self.waiter("second", "dev:b", "branch:main")
            result = self.request("runner", "claim", "--wait", "2", "branch:main")
            self.assertEqual(result.returncode, 3)
            self.assertIn("cycle", result.stderr)

    def test_stale_success_cannot_release_another_run_by_the_same_root(self):
        with self.held_run("branch:main") as proc:
            old = self.run_owner("dev:b")
            with closing(sqlite3.connect(self.registry)) as db:
                # Legacy clients compare the stored owner literally.
                self.assertEqual(db.execute("SELECT DISTINCT owner FROM claims").fetchall(), [(old,)])
            self.assertEqual(self.request(old, "claim", "dev:b").returncode, 1)
            self.assertEqual(self.request("runner", "transfer", "--from-owner", old, "dev:b").returncode, 0)
            self.assertEqual(self.request("runner", "release", "dev:b").returncode, 0)
            result = self.request("runner", "run", "dev:b", "--", sys.executable, "-c", "exit(7)")
            self.assertEqual(result.returncode, 7)
            current = self.run_owner("dev:b")
            self.assertNotEqual(current, old)
        self.assertEqual(proc.returncode, 3)
        self.assertEqual(self.run_owner("dev:b"), current)
        self.assertEqual(self.run_owner("branch:main"), old)

    def test_interrupted_run_retains_grant_until_reconciled(self):
        with self.held_run() as proc:
            proc.kill()
        self.assertEqual(self.request("two", "claim", "dev:b").returncode, 3)
        self.assertEqual(self.request("runner", "release", "dev:b").returncode, 3)
        holder = self.run_owner("dev:b")
        self.assertEqual(self.request("runner", "transfer", "--from-owner", holder, "dev:b").returncode, 0)
        self.assertEqual(self.request("runner", "release", "dev:b").returncode, 0)
        self.assertEqual(self.request("two", "claim", "dev:b").returncode, 0)
