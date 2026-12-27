"""Exercise the documented scorecard and command with synthetic measurements."""
import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
HEADER = (ROOT / "docs/evaluations.md").read_text(encoding="utf-8").split("```csv\n", 1)[1].splitlines()[0].split(",")


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.file = Path(directory.name) / "trials.csv"
        self.rows = []
        self.add_case("audit", "komdosh-architecture:design")

    def add_case(self, case, target):
        routes = {"baseline": "none", "explicit": target, "auto": target}
        if target == "komdosh-architecture:design":
            routes["compact"] = "komdosh-orchestrate:design"
        for trial in range(1, 4):
            for i, (mode, route) in enumerate(routes.items()):
                evidence = f"{case}-{trial}-{mode}.txt"
                (self.file.parent / evidence).write_text("test fixture", encoding="utf-8")
                row = dict.fromkeys(HEADER, 0)
                row.update(case=case, trial=trial, version="1" if i else "none", revision="fixture",
                           outcome="pass", goals_passed=4, goals_due=4, seconds_to_first_result=10 + i,
                           total_seconds=20 + i, metered_tokens=100 - i, evidence=evidence,
                           mode=mode, order=(i - trial + 1) % len(routes) + 1, route=route)
                self.rows.append(row)

    def compare(self, code, *cases):
        with self.file.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=HEADER)
            writer.writeheader()
            writer.writerows(self.rows)
        result = subprocess.run([sys.executable, "-B", ROOT / "scripts/compare_trials.py", self.file, *cases],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return result.stdout

    def test_complete_comparison(self):
        self.add_case("capacity", "komdosh-architecture:design")
        for case in ("retry", "rerun"):
            self.add_case(case, "komdosh-developer:engineering-standards")
        for case in ("release", "fork"):
            self.add_case(case, "komdosh-orchestrate:orchestrate")
        self.assertEqual(self.compare(0).count("auto pass=3/3"), 6)

    def test_matched_differences_and_unknown_costs(self):
        for row in self.rows:
            row["wait_seconds"] = "unknown"
        report = self.compare(0, "audit")
        self.assertIn("explicit - compact", report)
        self.assertIn("metered_tokens=-2 [-2,-2] n=3", report)
        self.assertIn("wait_seconds=unknown", report)
        self.compare(2)  # No evidence for the other five cases.

    def test_fractional_seconds_and_integer_counts(self):
        for row in self.rows:
            if row["mode"] == "baseline":
                row.update(seconds_to_first_result="1.25", total_seconds="2.5", wait_seconds="0.125")
        report = self.compare(0, "audit")
        self.assertIn("seconds_to_first_result=9.75 [9.75,9.75] n=3", report)
        self.assertIn("total_seconds=18.5 [18.5,18.5] n=3", report)
        self.assertIn("wait_seconds=-0.125 [-0.125,-0.125] n=3", report)
        for field in ("metered_tokens", "redundant_checks"):
            self.rows[0][field] = "1.25"
            self.compare(2, "audit")
            self.rows[0][field] = 0

    def test_exclude_bad_pair_and_report_missed_route(self):
        self.rows[1].update(escaped_defects=1, false_passes=1, metered_tokens=500)
        self.rows[2]["route"] = "none"
        report = self.compare(1, "audit")
        self.assertIn("escaped_defects=1", report)
        self.assertIn("false_passes=1", report)
        self.assertIn("auto pass=3/3", report)
        self.assertIn("routed=2/3", report)
        self.assertIn("evidence=audit-1-auto.txt", report)
        self.assertIn("metered_tokens=-1 [-1,-1] n=2", report)

    def test_missing_unknown_or_inconsistent_evidence(self):
        self.rows[1]["escaped_defects"] = "unknown"
        self.assertIn("explicit pass=2/3", self.compare(1, "audit"))
        self.rows[2]["redundant_checks"] = "unknown"
        self.assertIn("auto pass=2/3", self.compare(1, "audit"))
        self.rows[0]["outcome"] = "blocked"
        self.assertIn("blocked=1", self.compare(1, "audit"))
        for key, value in (("revision", "other"), ("order", 4), ("evidence", "absent"),
                           ("evidence", "audit-1-baseline.txt"), ("version", "other"),
                           ("goals_due", 3), ("total_seconds", "NaN"), ("metered_tokens", -1)):
            with self.subTest(key=key):
                original = self.rows[2][key]
                self.rows[2][key] = value
                self.compare(2, "audit")
                self.rows[2][key] = original
        self.rows.pop()
        self.compare(2, "audit")
