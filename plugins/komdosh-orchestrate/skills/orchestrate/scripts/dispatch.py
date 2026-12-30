"""Check actual Codex dispatch arguments and the independent final reply locally."""
import argparse
import json
import os
from datetime import datetime
from pathlib import Path
from uuid import UUID


class DispatchError(ValueError):
    """Safe to display. Never include log contents or underlying exception text."""


def require(value):
    if not value:
        raise ValueError()


def session(thread):
    thread = str(UUID(thread))
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    path, = (home / "sessions").glob(f"*/*/*/rollout-*-{thread}.jsonl")
    return path


def header(stream):
    record = json.loads(stream.readline(), object_pairs_hook=unique_fields)
    require(record["type"] == "session_meta" and record["payload"]["id"])
    return record["payload"]


def events(stream):
    for line in stream:
        require(line.endswith(b"\n"))
        record = json.loads(line, object_pairs_hook=unique_fields)
        if record["type"] in ("response_item", "event_msg"):
            yield record["payload"], record.get("timestamp")


def event_time(value):
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(instant.tzinfo)
    return instant


def unique_fields(pairs):
    fields = dict(pairs)
    require(len(fields) == len(pairs))
    return fields


def last_reply(stream, thread):
    seen = set()
    active = completed = reply = answered = None
    has_turn_ids = False
    for row, timestamp in events(stream):
        if row.get("thread_id", thread) != thread:
            require(row["thread_id"].strip())
            continue
        kind = row["type"]
        if kind == "task_started":
            active_id = row["turn_id"]
            require(active is None and active_id.strip() and active_id not in seen)
            seen.add(active_id)
            active = active_id
            completed = reply = None
        elif kind in {"task_complete", "turn_aborted"}:
            require(active and row["turn_id"] == active)
            if kind == "task_complete" and row.get("last_agent_message", reply) == reply:
                completed = active
            active = None
        elif kind == "item_completed":
            item = row["item"]
            if item["type"] == "AgentMessage" and item["phase"] == "final_answer":
                require(row["thread_id"] == thread)
                # Older logs contain final answers without any turn markers.
                if active:
                    require(reply is None and row["turn_id"] == active)
                has_turn_ids |= "turn_id" in row
                reply = "".join(part.get("text", "") for part in item["content"])
                answered = timestamp, row.get("completed_at_ms")
                completed = None
    require(reply)
    return json.loads(reply, object_pairs_hook=unique_fields), completed, bool(seen) or has_turn_ids, answered


def check_reply(parent, children, completions, followups, child, report):
    require(child.is_file())
    with child.open("rb") as stream:
        meta = header(stream)
        if meta["parent_thread_id"] != parent:
            raise DispatchError("Tester log parent does not match this root. Check the root and tester logs.")
        if meta["id"] not in children:
            raise DispatchError("No matching tester launch in this range. Check --after against the saved "
                                "mark before this tester's first launch.")
        for role in (children[meta["id"]], meta.get("agent_role")):
            if role and role.casefold().strip() in {"root", "author", "implementer", "self", "main",
                                                    "komdosh-implementer", "komdosh-backend-implementer",
                                                    "backend-implementer"}:
                return False
        reply, completed, framed, answered = last_reply(stream, meta["id"])
    require(report.is_file() and report.stat().st_size <= 1048576)
    receipt = json.loads(report.read_bytes(), object_pairs_hook=unique_fields)
    if reply != receipt or receipt["verdict"] != "PASS":
        return False
    require(not framed or completed)
    if meta["id"] in completions:
        require(completed and completed == completions[meta["id"]])
    if meta["id"] in followups:
        # A previous turn's completion notice may arrive after reassignment.
        requested, delivered = map(event_time, followups[meta["id"]])
        recorded, completed_ms = answered
        require(requested <= delivered < event_time(recorded))
        if completed_ms is not None:
            require(type(completed_ms) is int and completed_ms > delivered.timestamp() * 1000)
    return receipt["tester"] == meta["id"] and receipt["scope"] == "whole-task"


def check(stream, opts):
    parent = header(stream)["id"]
    if opts.mark:
        stream.seek(-1, os.SEEK_END)
        require(stream.read(1) == b"\n")
        print(stream.tell())
        return 0
    if opts.after:
        require(opts.after >= stream.tell())
        stream.seek(opts.after - 1)
        require(stream.read(1) == b"\n")
    allowed = set()
    for name, reason in opts.allow_full:
        require(name.strip() and reason.strip() and name not in allowed)
        allowed.add(name)
    calls, children, completions, followups = {}, {}, {}, {}
    seen = set()
    implicit = full = violations = 0
    for row, timestamp in events(stream):
        if row["type"] == "function_call" and row.get("name") in {"spawn_agent", "followup_task"}:
            key = row["call_id"]
            require(key.strip() and key not in seen)
            seen.add(key)
            calls[key] = row, timestamp
        if row["type"] != "item_completed":
            continue
        item = row["item"]
        if item["type"] != "SubAgentActivity":
            continue
        kind, key, child = item["kind"], item["id"], item["agent_thread_id"]
        if row["thread_id"] != parent:
            # A copied call belongs to the thread that recorded its launch.
            if key in calls and kind in {"started", "interacted"}:
                copied, _ = calls.pop(key)
                require(row["thread_id"].strip() and copied.get("thread_id", row["thread_id"]) == row["thread_id"])
                require(kind == "started" or copied["name"] == "followup_task")
            continue
        require(child.strip() and child != parent)
        if kind == "completed" and child in children:
            require(key.startswith("subagent-completed-") and key not in seen)
            seen.add(key)
            completions[child] = key.removeprefix("subagent-completed-")
            require(completions[child].strip())
        if kind != "started" and not (kind == "interacted" and key in calls):
            continue
        call, requested = calls.pop(key)
        if call["name"] == "followup_task":
            # A follow-up can restart an existing worker without a new launch.
            require(child in children or opts.after)
            followups[child] = requested, timestamp
            completions[child] = None
            continue
        require(kind == "started" and child not in children)
        args = json.loads(call["arguments"], object_pairs_hook=unique_fields)
        children[child] = args.get("agent_type")
        mode = args.get("fork_turns")
        if mode == "all":
            full += 1
            if args["task_name"] in allowed:
                allowed.remove(args["task_name"])
                continue
        elif mode == "none":
            continue
        else:
            implicit += 1
        violations += 1
    if calls:
        spawns = sum(row["name"] == "spawn_agent" for row, _ in calls.values())
        raise DispatchError(f"Unmatched calls (spawn_agent={spawns}, followup_task={len(calls) - spawns}). "
                            "Check launch, delivery and effects before retrying.")
    if not (children or followups):
        raise DispatchError("No matching spawn_agent or followup_task in this range. "
                            "Check the root log and the --after mark saved before dispatch.")
    require(not allowed or violations)
    print(f"started={len(children)} implicit={implicit} full={full} violations={violations}")
    if opts.reply and not check_reply(parent, children, completions, followups, *opts.reply):
        print("Final reply mismatch")
        return 1
    return int(violations != 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", nargs="?", type=Path, help="Root rollout (defaults to current thread)")
    parser.add_argument("--mark", action="store_true", help="Print starting byte before dispatch")
    parser.add_argument("--after", type=int, default=0, help="Start at a previous mark")
    parser.add_argument("--allow-full", nargs=2, action="append", default=[], metavar=("TASK", "REASON"))
    parser.add_argument("--reply", nargs=2, type=Path, metavar=("TESTER_LOG", "RECEIPT"))
    opts = parser.parse_args()
    try:
        require(not opts.mark or not (opts.after or opts.allow_full or opts.reply))
        log = opts.log or session(os.environ["CODEX_THREAD_ID"])
        require(log.is_file())
        with log.open("rb") as stream:
            return check(stream, opts)
    except DispatchError as error:
        parser.error(str(error))
    except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError):
        parser.error("Incomplete or unsupported evidence. Inspect the original local records.")


if __name__ == "__main__":
    raise SystemExit(main())
