import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "plugins/komdosh-orchestrate/skills/orchestrate/scripts/dispatch.py"


class DispatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "parent.jsonl"
        self.event(self.root, "session_meta", id="root")

    def event(self, log, kind, timestamp=None, **payload):
        record = dict(type=kind, payload=payload)
        if timestamp is not None:
            record["timestamp"] = timestamp
        with log.open("a") as out:
            print(json.dumps(record), file=out)

    def spawn(self, name, mode=None, parent="root", role="komdosh-tester"):
        args = dict(task_name=name, agent_type=role, message="private")
        if mode is not None:
            args["fork_turns"] = mode
        self.event(self.root, "response_item", type="function_call", name="spawn_agent",
                   call_id=name, arguments=json.dumps(args))
        self.activity(name, "started", name, parent)

    def activity(self, call_id, kind, child, parent="root", timestamp=None):
        self.event(self.root, "event_msg", timestamp=timestamp, type="item_completed", thread_id=parent,
                   item=dict(id=call_id, type="SubAgentActivity", kind=kind, agent_thread_id=child))

    def followup(self, call_id, kind="interacted"):
        self.event(self.root, "response_item", type="function_call", name="followup_task",
                   timestamp="2026-01-01T10:00:02.201Z",
                   call_id=call_id, arguments=json.dumps(dict(target="tester", message="private")))
        self.activity(call_id, kind, "tester", timestamp="2026-01-01T10:00:02.206Z")

    def check(self, *args, exit_code=0, error=None):
        proc = subprocess.run([sys.executable, SCRIPT, self.root, *args], text=True, capture_output=True)
        self.assertNotIn("private", proc.stdout + proc.stderr)
        self.assertEqual(proc.returncode, exit_code, proc.stderr + proc.stdout)
        if error:
            self.assertIn(error, proc.stderr)
        return proc.stdout.strip()

    def test_later_missing_argument_and_scoped_resume(self):
        self.spawn("inherited", parent="other")
        self.spawn("owner", "none")
        cursor = self.check("--mark")
        self.check()
        self.spawn("qa")
        self.check(exit_code=1)
        self.check("--after", cursor, exit_code=1)
        self.check("--after", str(self.root.stat().st_size), exit_code=2)

    def test_message_only_is_not_a_wave(self):
        self.spawn("owner", "none")
        cursor = self.check("--mark")
        self.event(self.root, "response_item", type="function_call", name="send_message",
                   call_id="private", arguments="private")
        self.check("--after", cursor, exit_code=2, error="No matching spawn_agent or followup_task")

    def test_explicit_exception_only(self):
        self.spawn("design", "all")
        self.check(exit_code=1)
        self.check("--allow-full", "design", "necessary context")
        self.check("--allow-full", "design", " ", exit_code=2)
        self.spawn("next")
        self.check("--allow-full", "next", "missing argument", exit_code=1)

    def test_account_for_every_launch_once(self):
        self.spawn("owner", "none")
        self.event(self.root, "response_item", type="function_call", name="spawn_agent",
                   call_id="new", arguments=json.dumps(dict(fork_turns="none")))
        self.check(exit_code=2, error="Unmatched calls (spawn_agent=1, followup_task=0)")
        self.activity("new", "started", "tester")
        self.assertIn("started=2", self.check())
        self.activity("new", "started", "tester")
        self.check(exit_code=2)

    def test_unmatched_calls_without_launch_or_delivery(self):
        for name in ("spawn_agent", "followup_task"):
            self.event(self.root, "response_item", type="function_call", name=name,
                       call_id="private-" + name, arguments=json.dumps(dict(message="private")))
        self.check(exit_code=2, error="Unmatched calls (spawn_agent=1, followup_task=1)")

    def test_unknown_start_duplicate_call_or_child(self):
        self.spawn("owner", "none")
        original = self.root.read_bytes()
        self.activity("unknown", "started", "tester")
        self.check(exit_code=2)
        self.root.write_bytes(original)
        self.spawn("owner", "none")
        self.check(exit_code=2)
        self.root.write_bytes(original)
        self.event(self.root, "response_item", type="function_call", name="spawn_agent",
                   call_id="new", arguments=json.dumps(dict(fork_turns="none")))
        self.activity("new", "started", "owner")
        self.check(exit_code=2)

    def prepare_tester(self, parent="root"):
        self.spawn("tester", "none")
        self.child = self.root.with_name("child.jsonl")
        self.event(self.child, "session_meta", id="tester", parent_thread_id=parent)
        report = self.root.with_name("receipt.json")
        self.receipt = dict(verdict="PASS", scope="whole-task", tester="tester", attempt="a"*32,
                            candidate="revision", stage="local", evidence="private")
        report.write_text(json.dumps(self.receipt))
        return "--reply", self.child, report

    def turn(self, kind, turn_id):
        self.event(self.child, "event_msg", type=kind, turn_id=turn_id, root_turn_id="parent-turn")

    def final(self, turn_id, verdict="PASS", timestamp=None, **timing):
        text = json.dumps(dict(self.receipt, verdict=verdict))
        self.event(self.child, "event_msg", timestamp=timestamp, type="item_completed",
                   thread_id="tester", turn_id=turn_id, **timing,
                   item=dict(type="AgentMessage", phase="final_answer", content=[dict(text=text)]))

    def test_wrong_tester_parent(self):
        args = self.prepare_tester(parent="private")
        self.turn("task_started", "one")
        self.final("one")
        self.turn("task_complete", "one")
        self.check(*args, exit_code=2, error="Tester log parent does not match this root")

    def test_followup_and_parent_completion(self):
        args = self.prepare_tester()
        self.turn("task_started", "one")
        self.final("one")
        self.turn("task_complete", "one")
        self.activity("subagent-completed-one", "completed", "tester")
        self.check(*args)
        cursor = self.check("--mark")
        self.followup("second")
        self.assertIn("started=0", self.check("--after", cursor))
        self.check(*args, exit_code=2)
        self.turn("task_started", "two")
        self.final("two", timestamp="2026-01-01T10:00:03.123Z")
        self.turn("task_complete", "two")
        self.activity("subagent-completed-two", "completed", "tester")
        self.assertIn("started=1", self.check(*args))
        self.check("--after", cursor, *args, exit_code=2, error="No matching tester launch in this range")
        self.followup("third", "started")
        self.assertIn("started=1", self.check())
        self.turn("task_started", "three")
        self.final("three", "BLOCKED")
        self.turn("task_complete", "three")
        self.activity("subagent-completed-three", "completed", "tester")
        self.check(*args, exit_code=1)

    def test_running_followup_needs_a_later_answer_not_just_a_late_notice(self):
        args = self.prepare_tester()
        self.turn("task_started", "one")
        self.followup("again")
        self.activity("subagent-completed-one", "completed", "tester", timestamp="2026-01-01T10:00:02.210Z")
        initial = self.child.read_bytes()
        for timestamp, expected in (("2026-01-01T10:00:02.190Z", 2),
                                    ("2026-01-01T10:00:02.206Z", 2),
                                    ("2026-01-01T11:00:02.205+01:00", 2),
                                    ("2026-01-01T10:00:02.207Z", 0),
                                    (None, 2), ("invalid", 2)):
            with self.subTest(timestamp=timestamp):
                self.child.write_bytes(initial)
                self.final("one", timestamp=timestamp)
                self.turn("task_complete", "one")
                self.check(*args, exit_code=expected)
        self.child.write_bytes(initial)
        self.final("one", timestamp="2026-01-01T10:00:02.207Z", completed_at_ms=1767261602190)
        self.turn("task_complete", "one")
        self.check(*args, exit_code=2)

    def test_incomplete_or_interrupted_followup_never_reuses_pass(self):
        args = self.prepare_tester()
        self.turn("task_started", "one")
        self.final("one")
        self.check(*args, exit_code=2)
        self.turn("task_complete", "one")
        self.check(*args)
        self.turn("task_started", "two")
        self.check(*args, exit_code=2)
        self.turn("turn_aborted", "two")
        self.check(*args, exit_code=2)
        self.turn("task_started", "three")
        self.turn("task_complete", "three")
        self.check(*args, exit_code=2)
        self.turn("task_started", "four")
        self.final("four")
        self.turn("task_complete", "four")
        self.check(*args)
        self.followup("pending")
        self.check(*args, exit_code=2)

    def test_mismatched_turn_ids(self):
        args = self.prepare_tester()
        self.final(None)
        self.check(*args, exit_code=2)
        self.turn("task_started", "one")
        initial = self.child.read_bytes()
        self.final("other")
        self.turn("task_complete", "one")
        self.check(*args, exit_code=2)
        self.child.write_bytes(initial)
        self.final("one")
        self.turn("task_complete", "other")
        self.check(*args, exit_code=2)
        self.child.write_bytes(initial)
        self.final("one")
        self.event(self.child, "event_msg", type="task_complete")
        self.check(*args, exit_code=2)
        self.child.write_bytes(initial)
        self.final("one")
        self.event(self.child, "event_msg", type="task_complete", turn_id="one",
                   last_agent_message='{"verdict":"BLOCKED"}')
        self.check(*args, exit_code=2)
        self.child.write_bytes(initial)
        self.final("one")
        self.turn("task_complete", "one")
        self.activity("subagent-completed-other", "completed", "tester")
        self.check(*args, exit_code=2)

    def test_last_reply_must_match_the_actual_child(self):
        self.spawn("tester", "none")
        child = self.root.with_name("child.jsonl")
        verdict = self.root.with_name("final.json")
        self.event(child, "session_meta", id="tester", parent_thread_id="root")
        receipt = dict(verdict="PASS", scope="whole-task", tester="tester", attempt="a"*32,
                       candidate="revision", stage="release", evidence="private")
        verdict.write_text(json.dumps(receipt))
        args = ["--reply", child, verdict]
        def reply(who, obj):
            self.event(child, "event_msg", type="item_completed", thread_id=who,
                       item=dict(type="AgentMessage", phase="final_answer",
                                 content=[dict(type="Text", text=json.dumps(obj))]))
        reply("other", receipt)
        self.check(*args, exit_code=2)
        reply("tester", receipt)
        self.check(*args)
        reply("tester", dict(receipt, verdict="BLOCKED"))
        self.check(*args, exit_code=1)

    def test_replacement_tester_and_ambiguous_decisions(self):
        self.spawn("inherited")
        offset = self.check("--mark")
        child = self.root.with_name("child.jsonl")
        report = self.root.with_name("report.json")
        for name, assigned, actual in (("x", "komdosh-implementer", "komdosh-tester"),
                                       ("y", "worker", "komdosh-backend-implementer"),
                                       ("z", "komdosh-tester", "komdosh-tester")):
            self.spawn(name, "none", role=assigned)
            child.write_text("")
            self.event(child, "session_meta", id=name, parent_thread_id="root", agent_role=actual)
            receipt = json.dumps(dict(verdict="PASS", scope="whole-task", tester=name,
                                      attempt="a"*32, candidate="rev", stage="release", evidence="ok"))
            report.write_text(receipt)
            def answer(text):
                self.event(child, "event_msg", type="item_completed", thread_id=name,
                           item=dict(type="AgentMessage", phase="final_answer", content=[dict(text=text)]))
            answer(receipt)
            args = ["--reply", child, report]
            self.check("--after", offset, *args, exit_code=0 if name == "z" else 1)
        self.check(*args, exit_code=1)
        duplicate = '{"verdict":"BLOCKED",' + receipt[1:]
        report.write_text(duplicate)
        self.check("--after", offset, *args, exit_code=2)
        report.write_text(receipt)
        answer(duplicate)
        self.check("--after", offset, *args, exit_code=2)

    def test_refuse_unknown_or_truncated_records(self):
        self.spawn("tester", "none")
        with self.root.open("a") as log:
            log.write('{"private":')
        self.check(exit_code=2, error="Incomplete or unsupported evidence")
