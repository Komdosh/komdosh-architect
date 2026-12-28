"""Plan contention through the same command a root sees."""
import json
from pathlib import Path
import subprocess
import sys
import time
import unittest


WAVE = Path(__file__).resolve().parents[1] / "plugins/komdosh-orchestrate/skills/orchestrate/scripts/next_wave.py"


class NextWaveTests(unittest.TestCase):
    def wave(self, *args, free=3, capacity=3, age=0, invalid=False):
        result = subprocess.run(
            [sys.executable, "-B", WAVE, "--capacity", str(capacity), "--free", str(free),
             "--since", str(int(time.time()) - age), *args],
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 2 if invalid else 0, result.stderr)
        if invalid:
            self.assertFalse(result.stdout)
            self.assertIn("error:", result.stderr)
        else:
            return json.loads(result.stdout)

    def test_finish_then_unblock_before_expanding_at_equal_priority(self):
        plan = self.wave("--new", "N", "1", "--unblock", "U", "1",
                         "--finish", "QA", "1", "--finish", "LIVE", "1")
        self.assertEqual(plan, dict(fit=["QA", "LIVE", "U"], wait=["N"], oversize=[], review=False))

    def test_whole_group_before_backfill_and_other_pools_still_move(self):
        jobs = ("--new", "B", "1", "--finish", "A", "3")
        self.assertEqual(self.wave(*jobs, free=2)["wait"], ["A", "B"])
        self.assertEqual(self.wave(*jobs, free=2)["fit"], [])
        self.assertEqual(self.wave("--new", "C", "1", free=1)["fit"], ["C"])
        self.assertEqual(self.wave(*jobs)["fit"], ["A"])

    def test_impossible_group_never_blocks_feasible_work(self):
        plan = self.wave("--finish", "A", "4", "--new", "B", "2")
        self.assertEqual(plan["oversize"], ["A"])
        self.assertEqual(plan["fit"], ["B"])
        self.assertEqual(self.wave("--finish", "A", "1", free=0)["fit"], [])

    def test_review_due_without_claiming_an_outcome(self):
        for age, due in ((900, False), (1200, True), (3600, True)):
            with self.subTest(age=age):
                self.assertEqual(self.wave(age=age), dict(fit=[], wait=[], oversize=[], review=due))

    def test_invalid_budget_duplicate_or_unknown_demand_gives_no_candidates(self):
        for args in (["--free", "-1"], ["--free", "4"], ["--capacity", "0"],
                     ["--new", "N", "0"], ["--finish", "T", "unknown"],
                     ["--new", "T", "1", "--finish", "T", "2"]):
            with self.subTest(args=args):
                self.wave(*args, invalid=True)
        self.wave(age=-600, invalid=True)
