"""Run the packaged checklist against private, disposable journals."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "plugins/komdosh-orchestrate/skills/orchestrate/scripts/todo.py"


class TodoTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name) / "TODO.md"

    def call(self, *args, batch=None, ok=True):
        before = self.file.read_bytes() if self.file.exists() else None
        result = subprocess.run([sys.executable, SCRIPT, self.file, *(args or ["batch"])],
                                input=batch, text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        if not ok:
            self.assertEqual(before, self.file.read_bytes() if self.file.exists() else None)
        return result.stdout

    def test_existing_journal_parallel_work_and_resume(self):
        self.file.write_bytes(b"# Legacy\r\n- [x] old\r\n")
        self.call(batch="""add A API fixture 2
add B UI click 1
add C acceptance download 1 A B
start A backend
start B web
verify A 'report | two rows'""")
        view = self.call("show")
        self.assertIn("50% · 1/3", view)
        self.assertIn("waiting", view)
        self.assertTrue(self.file.read_bytes().startswith(b"# Legacy\r\n- [x] old\r\n"))
        self.call("start", "C", "tester", ok=False)
        self.call("after", "A", "C", ok=False)
        self.call("verify", "B", "", ok=False)
        self.call(batch="verify B click\nverify C download")
        self.call("check", ok=False)
        self.assertIn("100%", self.call("finish", "QA on revision B"))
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
        self.call("verify", "C", "pass", ok=False)
        self.assertIn("0% · 0/2", self.call("show"))
        self.assertIn("replaced by C", self.file.read_text())

    def test_decreasing_progress_and_atomic_rejection(self):
        self.assertIn("75%", self.call(batch="""add A one pass 1
add B two pass 1
add C three pass 1
add D four pass 1
verify A one
verify B two
verify C three"""))
        self.assertIn("50%", self.call(batch="add E five pass 1\nadd F six pass 1"))
        self.assertIn("33%", self.call("reopen", "A", "stale"))
        self.call(batch="start A user\nafter B missing", ok=False)
        self.call("finish", "premature", ok=False)
        self.file.write_text(self.file.read_text().replace("one", "changed", 1))
        self.call("start", "D", "user", ok=False)

    def test_only_current_state_survives(self):
        self.call("add", "-", "A | B & &#124;", "fixture", "1")
        self.call("add", "B", "consumer", "test", "1", "-")
        self.call("start", "-", "former")
        self.call("start", "-", "current")
        self.assertIn("waiting", self.call("show"))
        self.call(batch="verify - pass\nverify B pass\nfinish 'QA accepted'")
        self.call("check")
        self.assertIn("QA accepted", self.file.read_text())
        self.call("reopen", "-", "changed")
        view = self.call("show")
        self.assertIn("waiting", view)
        self.assertIn("current", view)
        for stale in ("former", "TODO history", "QA accepted", "verify B", "start -"):
            self.assertNotIn(stale, self.file.read_text())

    def test_upgrade_legacy_on_write(self):
        self.file.write_text("""Intro
<!-- komdosh-todo -->
## TODO

**100% · 1/1 verified**

| ID | Priority | Status | Result | Check | Weight | After | Owner | Evidence or reason |
|---|---|---|---|---|---|---|---|---|
| A | P1 | verified | API | fixture | 1 | - | - | ok |

### TODO history

    add A API fixture 1
    verify A ok
    finish passed
<!-- /komdosh-todo -->
Tail""")
        self.call("check")
        self.assertIn("TODO history", self.file.read_text())
        self.call("compact")
        self.call("check")
        self.assertNotIn("TODO history", self.file.read_text())
        self.assertTrue(self.file.read_text().startswith("Intro\n"))
        self.assertTrue(self.file.read_text().endswith("\nTail"))
        self.call("reopen", "A", "changed")
        self.call("check", ok=False)
