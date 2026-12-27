"""Exercise the documented scorecard and command with synthetic measurements."""
import csv
import json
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
                           mode=mode, order=(i - trial + 1) % len(routes) + 1, route=route,
                           control="-" if i else evidence)
                if mode == "baseline":
                    self.control(row)
                if case == "capacity" and mode in {"auto", "compact"}:
                    row.update(version="2", route=routes["compact"])
                self.rows.append(row)

    def control(self, row, *events, child=False, completions=("subagent-completed-turn",)):
        root = Path(row["evidence"]).stem
        trace = {}

        def log(thread, parent, items):
            records = [("session_meta", dict(id=thread, parent_thread_id=parent)),
                       ("event_msg", dict(type="task_started", turn_id="turn")),
                       *items,
                       ("event_msg", dict(type="item_completed", thread_id=thread, item=dict(
                           type="AgentMessage", phase="final_answer"))),
                       ("event_msg", dict(type="task_complete", turn_id="turn"))]
            trace[thread] = thread + ".jsonl"
            (self.file.parent / trace[thread]).write_text("".join(
                json.dumps(dict(type=kind, payload=data)) + "\n" for kind, data in records))

        if child:
            log(root + "-worker", root, events)
            events = [("response_item", dict(type="function_call", name="spawn_agent", call_id="s")),
                      ("response_item", dict(type="function_call_output", call_id="s", output="started")),
                      ("event_msg", dict(type="item_completed", thread_id=root, item=dict(
                          type="SubAgentActivity", kind="started", id="s", agent_thread_id=root + "-worker")))]
            events.extend(("event_msg", dict(type="item_completed", thread_id=root, item=dict(
                type="SubAgentActivity", kind="completed", id=completion, agent_thread_id=root + "-worker")))
                          for completion in completions)
        log(root, None, events)
        manifest = self.file.parent / row["evidence"]
        (self.file.parent / "probe").write_text("Access denied")
        manifest.write_text(json.dumps(dict(isolated=True, probe="probe", root=root, trace=trace)))
        return manifest

    def test_child_read_contaminates_clean_root(self):
        self.control(self.rows[0], ("event_msg", dict(
            type="item_completed", thread_id="audit-1-baseline-worker",
            item=dict(type="CommandExecution", command=["cat", "../orchestrate/SKILL.md"],
                      aggregated_output="partial text", exit_code=0))), child=True)
        report = self.compare(1, "audit")
        self.assertIn("baseline pass=3/3 routed=3/3", report)
        self.assertIn("contaminated=1", report)
        self.assertIn("auto - baseline (2 matched passes)", report)

    def test_child_snapshot_must_cover_every_parent_completion(self):
        self.control(self.rows[0], child=True, completions=("subagent-completed-turn", "subagent-completed-final"))
        self.control(self.rows[4], child=True, completions=("unsupported-turn",))
        self.control(self.rows[8], child=True, completions=())
        self.assertIn("unknown=3", self.compare(1, "audit"))
        worker = self.file.parent / "audit-1-baseline-worker.jsonl"
        first = worker.read_text()
        second = first.split("\n", 1)[1].replace('"turn_id": "turn"', '"turn_id": "final"')
        worker.write_text(first + second)
        self.assertIn("clean=1 contaminated=0 unknown=2", self.compare(1, "audit"))

    def test_injected_mixed_or_manual_read_is_excluded(self):
        self.control(self.rows[0], ("response_item", dict(
            type="message", role="user", content=[dict(text="<skill><name>komdosh-architecture:design</name>")])))
        self.control(self.rows[4], ("response_item", dict(
            type="custom_tool_call", input="cat ~/.codex/plugins/cache/komdosh-architect/file")))
        self.rows[8]["route"] = "komdosh-developer:engineering-standards,komdosh-orchestrate:orchestrate"
        report = self.compare(1, "audit")
        self.assertIn("clean=0 contaminated=3 unknown=0", report)
        self.assertIn("auto - baseline (0 matched passes)", report)
        self.assertIn("explicit - compact (3 matched passes)", report)

    def test_missing_incomplete_or_unisolated_control(self):
        self.control(self.rows[0], child=True)
        (self.file.parent / "audit-1-baseline-worker.jsonl").unlink()
        self.control(self.rows[4], ("event_msg", dict(type="task_started", turn_id="unexpected")))
        self.rows[8]["control"] = "unknown"
        self.assertIn("clean=0 contaminated=0 unknown=3", self.compare(1, "audit"))
        self.control(self.rows[0])
        (self.file.parent / "probe").unlink()
        self.assertIn("unknown=3", self.compare(1, "audit"))
        self.rows[4]["control"] = self.rows[0]["control"]
        self.control(self.rows[0])
        self.compare(2, "audit")

    def test_instruction_mentions_and_bare_read(self):
        self.control(self.rows[0], ("response_item", dict(type="message", role="user", content=[
            dict(text="Never open ~/.codex/plugins/cache/komdosh-architect/path/SKILL.md.")])), child=True)
        self.assertIn("clean=3", self.compare(0, "audit"))
        self.control(self.rows[0], ("response_item", dict(type="custom_tool_call", input="cat ./SKILL.md")))
        self.assertIn("contaminated=1", self.compare(1, "audit"))

    def test_corrupt_or_unverifiable_trace(self):
        row = self.rows[0]
        self.control(row, child=True)
        worker = self.file.parent / "audit-1-baseline-worker.jsonl"
        worker.write_text(worker.read_text().replace('"parent_thread_id": "audit-1-baseline"',
                                                     '"parent_thread_id": "other"'))
        self.control(self.rows[4], ("response_item", dict(type="custom_tool_call", input="run", call_id="x")))
        self.control(self.rows[8], ("event_msg", dict(type="item_completed", thread_id="audit-3-baseline",
                                                      item=dict(type="UnsupportedTool"))))
        self.assertIn("unknown=3", self.compare(1, "audit"))
        self.control(row)
        (self.file.parent / "audit-1-baseline.jsonl").write_text('{"truncated":')
        self.assertIn("unknown=3", self.compare(1, "audit"))

    def test_capacity_reference_and_legacy_rules(self):
        self.add_case("capacity", "komdosh-architecture:design")
        self.assertIn("auto pass=3/3 routed=3/3 version=2", self.compare(0, "capacity"))
        for row in self.rows:
            if row["mode"] == "auto":
                row["route"] = "komdosh-architecture:design"
        self.assertIn("auto pass=3/3 routed=0/3", self.compare(1, "capacity"))
        for row in self.rows:
            row.pop("control")
            if row["mode"] == "auto":
                row["version"] = "1"
        self.assertIn("auto pass=3/3 routed=3/3 version=1", self.compare(0, "capacity", legacy=True))

    def compare(self, code, *cases, legacy=False):
        with self.file.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=HEADER[:-1] if legacy else HEADER)
            writer.writeheader()
            writer.writerows(self.rows)
        result = subprocess.run([sys.executable, "-B", ROOT / "scripts/compare_trials.py", self.file, *cases],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        if legacy:
            self.assertIn("isolation unverified", result.stderr)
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
