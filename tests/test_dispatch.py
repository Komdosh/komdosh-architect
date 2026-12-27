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

    def event(self, log, kind, **payload):
        with log.open("a") as out:
            print(json.dumps(dict(type=kind, payload=payload)), file=out)

    def spawn(self, name, mode=None, parent="root", role="komdosh-tester"):
        args = dict(task_name=name, agent_type=role, message="private")
        if mode is not None:
            args["fork_turns"] = mode
        self.event(self.root, "response_item", type="function_call", name="spawn_agent",
                   call_id=name, arguments=json.dumps(args))
        self.event(self.root, "event_msg", type="item_completed", thread_id=parent,
                   item=dict(id=name, type="SubAgentActivity", kind="started", agent_thread_id=name))

    def check(self, *args, exit_code=0):
        proc = subprocess.run([sys.executable, SCRIPT, self.root, *args], text=True, capture_output=True)
        self.assertNotIn("private", proc.stdout + proc.stderr)
        self.assertEqual(proc.returncode, exit_code, proc.stderr + proc.stdout)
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

    def test_explicit_exception_only(self):
        self.spawn("design", "all")
        self.check(exit_code=1)
        self.check("--allow-full", "design", "necessary context")
        self.check("--allow-full", "design", " ", exit_code=2)
        self.spawn("next")
        self.check("--allow-full", "next", "missing argument", exit_code=1)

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
        self.check(exit_code=2)
