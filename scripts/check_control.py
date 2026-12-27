"""Audit one private baseline manifest and its Codex rollout tree. See docs/evaluations.md."""

import argparse
import json
from pathlib import Path
import re


# Catch relative reads and redirected output as well as installed paths and injected skills.
NAMES = r"(?:orchestrate|engineering-standards|design|pause|show-progress|unstuck)"
SKILL = re.compile(r"komdosh-(?:architect(?:ure)?|developer|orchestrate)/|<name>komdosh-"
                   rf"|name: *{NAMES}\\n", re.I)
RELATIVE = re.compile(rf"(?<![\w.-]){NAMES}/SKILL\.md|(?<![\w/.-])(?:\.{{1,2}}/)*SKILL\.md\b", re.I)


def require(condition):
    if not condition:
        raise ValueError()


def inspect_log(path, thread, parent, expected=None):
    require(path.is_file() and isinstance(thread, str) and thread.strip())
    children, started, spawns, calls = {}, set(), set(), set()
    completed = set()
    turn = None
    final = False
    with path.open("rb") as stream:
        first = json.loads(stream.readline())
        require(first["type"] == "session_meta" and first["payload"]["id"] == thread
                and first["payload"].get("parent_thread_id") == parent)
        for line in stream:
            require(line.endswith(b"\n"))
            row = json.loads(line)
            data = row["payload"]
            if row["type"] == "response_item":
                kind = data["type"]
                if kind == "message":
                    text = json.dumps(data["content"])
                    if ("<skill>" in text or data["role"] == "developer") and SKILL.search(text):
                        return None
                elif kind in {"function_call", "custom_tool_call"}:
                    text = json.dumps(data)
                    if SKILL.search(text) or RELATIVE.search(text):
                        return None
                    require(data["call_id"] not in calls)
                    calls.add(data["call_id"])
                    if data["name"] == "spawn_agent":
                        spawns.add(data["call_id"])
                elif kind in {"function_call_output", "custom_tool_call_output"}:
                    if SKILL.search(json.dumps(data["output"])):
                        return None
                    calls.remove(data["call_id"])
                else:
                    require(kind in {"reasoning", "agent_message", "additional_tools", "configuration_update"})
            elif row["type"] == "event_msg":
                kind = data["type"]
                if kind == "task_started":
                    require(not turn and isinstance(data["turn_id"], str) and data["turn_id"].strip())
                    turn, final = data["turn_id"], False
                elif kind == "task_complete":
                    require(turn and data["turn_id"] == turn and final and turn not in completed)
                    completed.add(turn)
                    turn = None
                elif kind == "item_completed":
                    require(turn and data["thread_id"] == thread)
                    item = data["item"]
                    if item["type"] == "AgentMessage":
                        final |= item["phase"] == "final_answer"
                    elif item["type"] == "SubAgentActivity":
                        child = item["agent_thread_id"]
                        if item["kind"] == "started":
                            require(item["id"] not in started)
                            started.add(item["id"])
                            children.setdefault(child, set())
                        elif item["kind"] == "completed":
                            key = item["id"]
                            require(isinstance(key, str) and key.startswith("subagent-completed-"))
                            child_turn = key.removeprefix("subagent-completed-")
                            require(child_turn.strip() and child_turn not in children[child])
                            children[child].add(child_turn)
                        else:
                            require(item["kind"] == "interacted")
                    elif item["type"] == "CommandExecution":
                        require(item["command"] and isinstance(item["aggregated_output"], str))
                        if SKILL.search(json.dumps(item)) or RELATIVE.search(json.dumps(item["command"])):
                            return None
                    else:
                        require(item["type"] in {"Reasoning", "CollabAgentToolCall", "FileChange", "UserMessage"})
                else:
                    require(kind in {"thread_settings_applied", "token_count"})
            else:
                require(row["type"] in {"turn_context", "world_state", "token_usage_record",
                                        "inter_agent_communication_metadata"})
    require(completed and not turn and not calls and spawns <= started)
    require(expected is None or completed == expected)
    return children


def check_control(file):
    try:
        require(file.is_file())
        control = json.loads(file.read_bytes())
        root, traces = control["root"], control["trace"]
        require(root and isinstance(traces, dict))
        pending, seen = [(root, None, None)], set()
        while pending:
            thread, parent, expected = pending.pop()
            require(thread not in seen)
            seen.add(thread)
            children = inspect_log(file.parent / traces[thread], thread, parent, expected)
            if children is None:
                return "contaminated", root
            pending.extend((child, thread, turns) for child, turns in children.items())
        probe = file.parent / control["probe"]
        require(seen == traces.keys() and control["isolated"] is True and probe.is_file() and probe.stat().st_size)
        return "clean", root
    except (ValueError, KeyError, TypeError, OSError, RecursionError):
        return "unknown", None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    result, _ = check_control(parser.parse_args().manifest)
    print(result)
    raise SystemExit({"clean": 0, "contaminated": 1, "unknown": 2}[result])
