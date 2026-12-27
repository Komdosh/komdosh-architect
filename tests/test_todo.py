"""Run the packaged checklist against private, disposable journals."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "plugins/komdosh-orchestrate/skills/orchestrate/scripts/todo.py"


class TodoTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name).resolve() / "TODO.md"

    def call(self, *args, batch=None, ok=True):
        before = self.file.read_bytes() if self.file.exists() else None
        result = subprocess.run([sys.executable, SCRIPT, self.file, *(args or ["batch"])],
                                input=batch, text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        if not ok:
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(before, self.file.read_bytes() if self.file.exists() else None)
        return result.stdout

    def attempt(self, output, key):
        prefix = f"attempt {key} "
        tokens = [line[len(prefix):] for line in output.splitlines() if line.startswith(prefix)]
        self.assertEqual(len(tokens), 1, output)
        self.assertRegex(tokens[0], r"^[0-9a-f]{32}$")
        return tokens[0]

    def start(self, key, owner="worker"):
        return self.attempt(self.call("start", key, owner), key)

    def verify(self, key, evidence):
        return self.call("verify", key, self.start(key), evidence)

    def assign(self):
        token = self.attempt(self.call("start-final", "tester", "rev B", "local"), "FINAL")
        return dict(verdict="PASS", scope="whole-task", tester="tester", attempt=token,
                    candidate="rev B", stage="local", evidence="Observed both rows on revision B")

    def finish(self, name):
        (self.file.parent / name).write_text(json.dumps(self.assign()))
        return self.call("finish", "PASS", name)

    def test_summary_cannot_close_a_plan(self):
        self.call("add", "FINAL", "scenario", "test", "1")
        token = self.start("FINAL", "tester")
        self.call("verify", "FINAL", token, "scenario.md")
        (self.file.parent / "final.md").write_text(
            "Root summary. CI passed. Independent whole-task verdict pending.")
        self.call("finish", "PASS", "final.md", ok=False)
        self.assertIn("99%", self.call("check", ok=False))
        self.assertNotEqual(token, self.assign()["attempt"])
        self.call("finish", "PASS", "final.md", ok=False)

    def test_final_assignment_is_separate_and_invalidated_by_changes(self):
        self.call("add", "Q", "scenario", "test", "1")
        self.call("start-final", "tester", "rev B", "local", ok=False)
        self.call("verify", "Q", self.start("Q", "tester"), "scenario.md")
        for label in (" ROOT ", "Main", "self", "author", "implementer", "komdosh-implementer",
                      "komdosh-backend-implementer", "-", ""):
            self.call("start-final", label, "rev B", "local", ok=False)
        self.call("start-final", "tester", " ", "local", ok=False)
        self.call("start-final", "tester", "rev B", "-", ok=False)
        self.call("start-final", "tester", "  rev B  ", "local")
        self.assertIn('"  rev B  "', self.call("show"))
        first = self.assign()
        second = self.assign()
        self.assertNotEqual(first["attempt"], second["attempt"])
        view = self.call("show")
        self.assertNotIn(first["attempt"], view)
        for key in ("tester", "candidate", "stage", "attempt"):
            self.assertIn(second[key], view)
        report = self.file.parent / "report"
        report.write_text(json.dumps(first))
        self.call("finish", "PASS", "report", ok=False)
        report.write_text(json.dumps(second))
        self.call(batch="add B new check 1\nretire B removed")
        self.assertNotIn(second["attempt"], self.call("show"))
        self.call("finish", "PASS", "report", ok=False)
        self.finish("report")
        self.assertIn("99%", self.call("start-final", "other", "rev C", "dev"))
        self.call("finish", "PASS", "report", ok=False)
        self.call("check", ok=False)

    def test_final_report_requires_exact_fields_utf8_and_size(self):
        self.call("add", "Q", "scenario", "test", "1")
        self.verify("Q", "scenario.md")
        data = self.assign()
        report = self.file.parent / "report"
        self.call("finish", "PASS", "report", ok=False)
        for key, value in (("verdict", "FAIL"), ("scope", "scenario"), ("tester", "other"),
                           ("attempt", ""), ("candidate", "rev C"), ("stage", "dev"),
                           ("evidence", "  "), ("evidence", "-"), ("evidence", "\ud800"),
                           ("evidence", 42), ("extra", True)):
            with self.subTest(key=key, value=value):
                report.write_text(json.dumps({**data, key: value}))
                self.call("finish", "PASS", "report", ok=False)
        raw = json.dumps(data).encode()
        for content in (b"[]", b"{}", raw + b"\xff", b'{"verdict":"FAIL",' + raw[1:],
                        raw.decode().encode("utf-16"), raw.ljust(1024 * 1024 + 1)):
            report.write_bytes(content)
            self.call("finish", "PASS", "report", ok=False)
        report.write_bytes(raw.ljust(1024 * 1024))
        self.call(batch="priority Q P0\nfinish PASS report")
        self.call("check")

    def test_final_report_rejects_nonregular_files_links_and_aliases(self):
        self.call("add", "Q", "scenario", "test", "1")
        self.verify("Q", "scenario.md")
        root = self.file.parent
        report = root / "report"
        report.write_text(json.dumps(self.assign()))
        (root / "link").symlink_to(report)
        (root / "loop").symlink_to(root / "loop")
        (root / "dir").symlink_to(root)
        (root / "sub").mkdir()
        (root / "opaque:ticket").write_bytes(report.read_bytes())
        os.mkfifo(root / "pipe")
        for name in ("sub", "link", "loop", "dir/report", "sub/../report", "pipe", "opaque:ticket", report.as_uri()):
            self.call("finish", "PASS", name, ok=False)
        os.link(report, root / "hardlink")
        self.call("finish", "PASS", "report", ok=False)
        (root / "hardlink").unlink()
        (root / "scenario.md").symlink_to(report)
        self.call("finish", "PASS", "report", ok=False)
        (root / "scenario.md").unlink()
        self.call("finish", "PASS", str(report))
        self.call("check")

    def test_accepted_file_is_bound_to_its_original_bytes(self):
        self.call("add", "Q", "scenario", "test", "1")
        self.verify("Q", "scenario.md")
        self.finish("report")
        original = self.file.read_bytes()
        self.call("finish", "PASS", "report")
        report = self.file.parent / "report"
        (self.file.parent / "copy").write_bytes(report.read_bytes())
        self.call("finish", "PASS", "copy", ok=False)
        report.write_bytes(report.read_bytes() + b"\n")
        self.assertIn("99%", self.call("show"))
        self.assertNotIn("100%", self.call("check", ok=False))
        self.call("finish", "PASS", "report", ok=False)
        report.unlink()
        self.assertIn("99%", self.call("show"))
        self.assertIn("99%", self.call("check", ok=False))
        self.assertEqual(self.file.read_bytes(), original)
        self.finish("report")
        self.call("check")

    def test_priority_only_preserves_acceptance(self):
        self.call("add", "A", "preview", "read-only", "1")
        self.verify("A", "audit")
        self.finish("independent")
        self.call("priority", "A", "P0")
        self.assertIn("Evidence: independent", self.call("check"))
        self.call("reopen", "A", "new image")
        self.call("check", ok=False)

    def test_shared_branch_drift_and_scoped_recheck(self):
        root = self.file.parent

        def git(*args):
            return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

        git("init", "-q")
        self.call(batch="""add chart template render 1
add image runtime digest 1
add live workflow preview 1 chart image
add ci current-head pipeline 1
add release promotion accepted 1 live ci""")
        for key in ("chart", "image", "live", "ci"):
            self.verify(key, key + "-report")
        promotion = self.start("release")
        for name in ("shared", "service", "neighbor"):
            (root / name).write_text("v1")
        git("add", "shared", "service", "neighbor")
        for name, stale in (("neighbor", []), ("shared", ["chart"]), ("service", ["image"])):
            before = git("write-tree")
            (root / name).write_text("v2")
            git("add", name)
            after = git("write-tree")
            changed = []
            for key, path in (("chart", "shared"), ("image", "service")):
                code = subprocess.run(["git", "--literal-pathspecs", "diff", "--quiet",
                                       "--no-ext-diff", "--no-textconv", "--ignore-submodules=none",
                                       before, after, "--", path], cwd=root).returncode
                self.assertIn(code, (0, 1))
                if code:
                    changed.append(key)
            self.assertEqual(changed, stale)
            self.call(batch="\n".join(f"reopen {k} changed" for k in ["ci", *changed]))
            self.call("verify", "release", promotion, "stale", ok=False)
            self.call("start", "release", "worker", ok=False)
            view = self.call("show")
            for key in ("chart", "image", "live"):
                if key in changed or (key == "live" and changed):
                    self.assertNotIn(key + "-report", view)
                    self.verify(key, key + "-report")
                else:
                    self.assertIn(key + "-report", view)
            self.verify("ci", "current pipeline")
            promotion = self.start("release")

    def test_existing_journal_parallel_work_and_resume(self):
        self.file.write_bytes(b"# Legacy\r\n- [x] old\r\n")
        assignments = self.call(batch="""add A API fixture 2
add B UI click 1
add C acceptance download 1 A B
start A backend
start B web""")
        a = self.attempt(assignments, "A")
        b = self.attempt(assignments, "B")
        self.call("verify", "A", b, "wrong assignment", ok=False)
        self.call("verify", "A", a, "report | two rows")
        view = self.call("show")
        self.assertIn("50% · 1/3", view)
        self.assertIn("waiting", view)
        self.assertIn(b, view)
        self.assertNotIn(a, view)
        self.assertTrue(self.file.read_bytes().startswith(b"# Legacy\r\n- [x] old\r\n"))
        self.call("start", "C", "tester", ok=False)
        self.call("after", "A", "C", ok=False)
        self.call("verify", "B", b, "", ok=False)
        self.assertIn("unblocked C", self.call("verify", "B", b, "click"))
        self.call("verify", "C", "-", "download", ok=False)
        c = self.start("C", "tester")
        self.call("verify", "C", c, "download")
        self.call("check", ok=False)
        self.assertIn("100%", self.finish("QA on revision B"))
        self.call("check")
        self.assertIn("25% · 1/3", self.call("reopen", "A", "revision moved"))
        self.call("check", ok=False)

    def test_replan_and_block(self):
        self.call(batch="add A mock click 1\nadd B integration test 1 A")
        self.call("retire", "A", "obsolete", ok=False)
        self.call(batch="""add C server response 1
after B C
retire A 'replaced by C'
priority C P0
block C unavailable""")
        self.call("add", "A", "other", "test", "1", ok=False)
        self.call("verify", "C", "-", "pass", ok=False)
        self.assertIn("0% · 0/2", self.call("show"))
        self.assertIn("replaced by C", self.file.read_text())

    def test_decreasing_progress_and_atomic_rejection(self):
        self.call(batch="add A one pass 1\nadd B two pass 1\nadd C three pass 1\nadd D four pass 1")
        self.verify("A", "one")
        self.verify("B", "two")
        self.assertIn("75%", self.verify("C", "three"))
        self.assertIn("50%", self.call(batch="add E five pass 1\nadd F six pass 1"))
        self.assertIn("33%", self.call("reopen", "A", "stale"))
        self.call(batch="start A user\nafter B missing", ok=False)
        self.call("finish", "PASS", "premature", ok=False)
        self.file.write_text(self.file.read_text().replace("one", "changed", 1))
        self.call("start", "D", "user", ok=False)

    def test_only_current_state_survives(self):
        self.call("add", "-", "A | B & &#124;", "fixture", "1")
        self.call("add", "B", "consumer", "test", "1", "-")
        self.call("start", "-", "former")
        current = self.start("-", "current")
        self.assertIn("waiting", self.call("show"))
        started = self.call(batch=f"verify - {current} pass\nstart B worker")
        b = self.attempt(started, "B")
        self.call("verify", "B", b, "pass")
        self.finish("QA accepted")
        self.call("check")
        self.assertIn("QA accepted", self.file.read_text())
        self.call("reopen", "-", "changed")
        view = self.call("show")
        self.assertIn("waiting", view)
        self.assertIn("current", view)
        for stale in ("former", "TODO history", "QA accepted", "verify B", "start -"):
            self.assertNotIn(stale, self.file.read_text())

    def test_late_reports_after_dependency_change_handover_and_retry(self):
        self.call(batch="add X build compile 1\nadd QA acceptance test 1 X")
        self.verify("X", "v1")
        first = self.start("QA", "worker1")
        self.assertIn("stale X QA", self.call("reopen", "X", "v2"))
        self.call("verify", "QA", first, "v1", ok=False)
        self.assertIn("unblocked QA", self.verify("X", "v2"))
        second = self.start("QA", "worker2")
        self.call("verify", "QA", first, "report-worker1-v1", ok=False)
        self.call("verify", "QA", "report-worker1-v1", ok=False)
        self.assertIn(second, self.call("show"))
        third = self.start("QA", "worker3")
        self.call("verify", "QA", second, "late handover", ok=False)
        fourth = self.attempt(self.call(batch="reopen QA retry\nstart QA worker3"), "QA")
        self.call("verify", "QA", third, "late retry", ok=False)
        self.call("verify", "QA", fourth, "v2")
        self.call("verify", "QA", fourth, "duplicate", ok=False)

    def test_missing_marker_is_an_id_but_not_an_owner_or_evidence(self):
        self.call("add", "-", "check", "test", "1")
        self.call("start", "-", "-", ok=False)
        token = self.start("-")
        self.call("verify", "-", token, " - ", ok=False)
        self.call("verify", "-", token, "test-report")
        self.call("finish", "PASS", "-", ok=False)
        self.assertIn("99%", self.call("check", ok=False))
        self.assertIn("100%", self.finish("qa-report"))

    def test_only_explicit_pass_with_final_evidence_finishes(self):
        self.call("add", "A", "check", "test", "1")
        self.assertIn("99%", self.verify("A", "test-report"))
        path = self.file.parent / "qa/revision-B.txt"
        path.parent.mkdir()
        path.write_text(json.dumps(self.assign()))
        for args in (("FAIL: final QA rejected this revision",), ("FAIL", "report"),
                     ("BLOCKED", "waiting"), ("PENDING", "ci"), ("PASS",), ("PASS", "   ")):
            self.call("finish", *args, ok=False)
        self.assertIn("99%", self.call("check", ok=False))
        self.call("finish", "PASS", "qa/revision-B.txt")
        self.assertIn("Verdict: PASS\nEvidence: qa/revision-B.txt", self.call("check"))

    def test_final_report_must_be_separate_from_item_evidence(self):
        self.call("add", "Q", "scenario", "test", "1")
        self.verify("Q", "scenario.md")
        report = self.file.parent / "scenario.md"
        report.write_text(json.dumps(self.assign()))
        (self.file.parent / "link").symlink_to(report)
        os.link(report, self.file.parent / "hardlink")
        for alias in ("scenario.md", " ./scenario.md ", "sub/../scenario.md", str(report), "link", "hardlink"):
            with self.subTest(alias=alias):
                self.call("finish", "PASS", alias, ok=False)
        self.call(batch="priority Q P2\nfinish PASS link", ok=False)
        self.assertIn("99%", self.call("check", ok=False))
        self.finish("acceptance.md")
        self.call("check")
        (self.file.parent / "acceptance.md").unlink()
        (self.file.parent / "acceptance.md").symlink_to(report)
        self.assertNotIn("100%", self.call("check", ok=False))
        self.finish("new acceptance.md")
        self.call("check")

    def test_priority_rechecks_retained_verdict_even_on_no_op(self):
        self.call("add", "Q", "scenario", "test", "1")
        self.verify("Q", "report.md")
        report = self.file.parent / "report.md"
        report.write_text("scenario passed")
        for priority in ("P1", "P2"):
            with self.subTest(priority=priority):
                final = self.file.parent / f"acceptance-{priority}.md"
                self.finish(final.name)
                final.unlink()
                final.symlink_to(report)
                self.assertIn("99%", self.call("show"))
                self.assertIn("99%", self.call("priority", "Q", priority))
                self.assertNotIn("Verdict: PASS", self.file.read_text())
                self.assertIn(f"| Q | {priority} | verified |", self.call("check", ok=False))

    def test_only_item_evidence_accepts_opaque_references(self):
        self.call("add", "Q", "scenario", "test", "1")
        self.verify("Q", "https://example.org/a//b")
        self.call("finish", "PASS", "https://example.org/a//b", ok=False)
        self.assign()
        self.call("finish", "PASS", "https://example.org/a/b", ok=False)
        self.finish("2026-12-27T18:30Z.json")
        self.call("check")

    def test_no_op_commands_preserve_attempt_file_and_finish(self):
        self.call(batch="""add API service pass 1
add UI ui pass 1
add QA acceptance test 1 API UI
add DEPLOY deploy smoke 1 QA""")
        self.verify("API", "ok")
        self.verify("UI", "ok")
        token = self.start("QA")
        inode = self.file.stat().st_ino
        replay = self.call(batch="after QA UI API\nstart QA worker")
        self.assertEqual(self.attempt(replay, "QA"), token)
        self.assertEqual(inode, self.file.stat().st_ino)
        self.call("verify", "QA", token, "ok")
        self.verify("DEPLOY", "ok")
        self.finish("release report")
        original = self.file.read_bytes()
        inode = self.file.stat().st_ino
        summary = self.call(batch="after QA API UI\nafter QA UI API\npriority API P1")
        self.assertIn("100% · 4/4", summary)
        self.assertEqual(summary.splitlines()[1:], ["changed", "unblocked", "stale"])
        self.assertEqual(original, self.file.read_bytes())
        self.assertEqual(inode, self.file.stat().st_ino)
        self.call("check")
        change = self.call("after", "QA", "UI")
        self.assertIn("50% · 2/4", change)
        self.assertIn("stale QA DEPLOY", change)
        self.call("check", ok=False)
        active = self.start("QA")
        self.call("after", "QA", "API")
        self.start("QA")
        self.call("verify", "QA", active, "previous input", ok=False)

    def test_large_plan_writes_only_print_delta(self):
        self.call(batch="\n".join(f"add A{i} r {'f' * 500} 1" for i in range(123)))
        self.assertGreater(len(self.call("show")), 60000)
        summary = self.call("priority", "A72", "P0")
        self.assertEqual(summary.splitlines(), ["0% · 0/123 verified", "changed A72", "unblocked", "stale"])

    def test_upgrade_history_requires_migration_and_new_acceptance(self):
        self.file.write_text("""Intro
<!-- komdosh-todo -->
## TODO

**100% · 1/1 verified**

| ID | Priority | Status | Result | Check | Weight | After | Owner | Evidence or reason |
|---|---|---|---|---|---|---|---|---|
| A | P1 | verified | API | fixture | 1 | - | - | - |

### TODO history

    add A API fixture 1
    start A -
    verify A -
    finish passed
<!-- /komdosh-todo -->
Tail""")
        original = self.file.read_bytes()
        self.assertIn("99% · 1/1", self.call("show"))
        self.assertIn("Unconfirmed legacy verdict: passed", self.call("check", ok=False))
        self.assertEqual(original, self.file.read_bytes())
        self.assertIn("TODO history", self.file.read_text())
        self.call("compact", ok=False)
        self.call("reopen", "A", "changed", ok=False)
        self.call("migrate")
        self.call("check", ok=False)
        self.call("finish", "PASS", "current report", ok=False)
        self.call("reopen", "A", "missing evidence")
        self.verify("A", "fixture report")
        self.finish("current report")
        self.call("check")
        self.assertNotIn("TODO history", self.file.read_text())
        self.assertTrue(self.file.read_text().startswith("Intro\n"))
        self.assertTrue(self.file.read_text().endswith("\nTail"))
        self.call("reopen", "A", "changed")
        self.call("check", ok=False)

    def test_pre_assignment_v6_pass_remains_readable(self):
        # Written by the 6.6.0 helper at f6be9bb.
        original = """<!-- komdosh-todo -->
## TODO (v6)

**100% · 2/2 verified**

| ID | Priority | Status | Result | Check | Weight | After | Owner | Evidence or reason | Attempt |
|---|---|---|---|---|---|---|---|---|---|
| Q | P1 | verified | Check Q | Observed Q | 1 | - | tester | Q.md | - |
| D | P1 | verified | Check D | Observed D | 1 | Q | root | D.md | - |

Verdict: PASS
Evidence: final.md
<!-- sha256 8c7be6ea5b03a084d4f9d4a2a0fe7f8a04092c8c019d33d9795d87b65ec07737 -->
<!-- /komdosh-todo -->
"""
        self.file.write_text(original)
        self.assertIn("100%", self.call("check"))
        self.assertEqual(original, self.file.read_text())
        self.call("finish", "PASS", "replacement", ok=False)
        self.call("start-final", "tester", "rev B", "local", ok=False)
        self.assertIn("99%", self.call("migrate"))
        self.assertIn("## TODO (v7)", self.call("check", ok=False))
        self.finish("replacement")
        self.call("check")

    def test_history_replays_legacy_after_and_validates_original_table(self):
        # Generated by the history writer at ed1ac99, including its non-idempotent after.
        original = """<!-- komdosh-todo -->
## TODO

**50% · 1/2 verified**

| ID | Priority | Status | Result | Check | Weight | After | Owner | Evidence or reason |
|---|---|---|---|---|---|---|---|---|
| A | P1 | verified | API | fixture | 1 | - | - | ok |
| B | P1 | ready | dependent | test | 1 | A | web | Recheck after change to B |

### TODO history

    add A API fixture 1
    add B dependent test 1 A
    verify A ok
    start B web
    verify B passed
    finish passed
    after B A
<!-- /komdosh-todo -->
"""
        self.file.write_text(original.replace("verify A ok", "verify A changed"))
        self.call("migrate", ok=False)
        self.file.write_text(original)
        self.assertIn("50% · 1/2", self.call("migrate"))
        self.assertIn("Recheck after change to B", self.call("show"))

    def test_snapshot_migration_keeps_evidence_and_resets_legacy_assignments(self):
        # Written by the 5.5 helper at e47e486.
        self.file.write_text("""<!-- komdosh-todo -->
## TODO

**50% · 1/2 verified**

| ID | Priority | Status | Result | Check | Weight | After | Owner | Evidence or reason |
|---|---|---|---|---|---|---|---|---|
| A | P1 | verified | A &#124; B &amp; &amp;#124; | fixture | 1 | - | - | ok |
| B | P1 | active | dependent | test | 1 | A | web | - |
<!-- sha256 275f40081957eb7ae54436782e80928ef71d7aa96ab5751dc3a9b85d21db210d -->
<!-- /komdosh-todo -->
""")
        self.call("start", "B", "web", ok=False)
        self.assertIn("stale B", self.call("migrate"))
        self.assertIn("A &#124; B &amp; &amp;#124;", self.call("show"))
        self.call("verify", "B", "-", "late", ok=False)
        self.assertIn("99% · 2/2", self.call("verify", "B", self.start("B", "web"), "report"))

    def test_snapshot_with_negative_verdict_never_passes_implicitly(self):
        original = """<!-- komdosh-todo -->
## TODO

**100% · 1/1 verified**

| ID | Priority | Status | Result | Check | Weight | After | Owner | Evidence or reason |
|---|---|---|---|---|---|---|---|---|
| A | P1 | verified | check | test | 1 | - | qa | test-report |

Verdict: FAIL: final QA rejected this revision
<!-- sha256 8e4dd81f9331f56f1bdea48b919fb831463c8cba6630dc274ef3bf0e8911ec80 -->
<!-- /komdosh-todo -->
"""
        self.file.write_text(original.replace("FAIL", "PASS"))
        self.call("migrate", ok=False)
        self.file.write_text(original)
        self.assertIn("Unconfirmed legacy verdict: FAIL", self.call("show"))
        self.assertIn("99% · 1/1", self.call("check", ok=False))
        self.call("finish", "PASS", "report", ok=False)
        self.call(batch="migrate\nfinish PASS report", ok=False)
        self.assertEqual(original, self.file.read_text())
        self.assertIn("99% · 1/1", self.call("migrate"))
        self.assertIn("test-report", self.call("check", ok=False))
        self.finish("current report")
        self.assertIn("100%", self.call("check"))
