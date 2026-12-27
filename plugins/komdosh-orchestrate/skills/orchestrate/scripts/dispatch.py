"""Check actual Codex dispatch arguments and the independent final reply locally."""
import argparse
import json
import os
from pathlib import Path
from uuid import UUID


def require(value):
    if not value:
        raise ValueError()


def session(thread):
    thread = str(UUID(thread))
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    path, = (home / "sessions").glob(f"*/*/*/rollout-*-{thread}.jsonl")
    return path


def header(stream):
    record = json.loads(stream.readline())
    require(record["type"] == "session_meta" and record["payload"]["id"])
    return record["payload"]


def events(stream):
    for line in stream:
        require(line.endswith(b"\n"))
        record = json.loads(line)
        if record["type"] in ("response_item", "event_msg"):
            yield record["payload"]


def unique_fields(pairs):
    fields = dict(pairs)
    require(len(fields) == len(pairs))
    return fields


def check_reply(parent, children, child, report):
    require(child.is_file())
    with child.open("rb") as stream:
        meta = header(stream)
        require(meta["parent_thread_id"] == parent and meta["id"] in children)
        for role in (children[meta["id"]], meta.get("agent_role")):
            if role and role.casefold().strip() in {"root", "author", "implementer", "self", "main",
                                                    "komdosh-implementer", "komdosh-backend-implementer",
                                                    "backend-implementer"}:
                return False
        reply = None
        for row in events(stream):
            if row.get("thread_id") == meta["id"] and row["type"] == "item_completed":
                item = row["item"]
                if item["type"] == "AgentMessage" and item["phase"] == "final_answer":
                    reply = "".join(part.get("text", "") for part in item["content"])
    require(reply and report.is_file() and report.stat().st_size <= 1048576)
    receipt = json.loads(report.read_bytes(), object_pairs_hook=unique_fields)
    return (receipt["tester"] == meta["id"] and receipt["scope"] == "whole-task"
            and receipt["verdict"] == "PASS" and json.loads(reply, object_pairs_hook=unique_fields) == receipt)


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
    calls, children = {}, {}
    implicit = full = violations = 0
    for row in events(stream):
        if row.get("type") == "function_call" and row.get("name") == "spawn_agent":
            calls[row["call_id"]] = row["arguments"]
        if row.get("thread_id") != parent or row["type"] != "item_completed":
            continue
        item = row["item"]
        if item["type"] != "SubAgentActivity" or item["kind"] != "started":
            continue
        # A follow-up can restart a worker without creating a new thread.
        if item["id"] not in calls:
            continue
        args = json.loads(calls.pop(item["id"]))
        children[item["agent_thread_id"]] = args.get("agent_type")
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
    require(children and (not allowed or violations))
    print(f"started={len(children)} implicit={implicit} full={full} violations={violations}")
    if opts.reply and not check_reply(parent, children, *opts.reply):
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
    except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError):
        parser.error("Incomplete or unsupported evidence. Inspect the original local records.")


if __name__ == "__main__":
    raise SystemExit(main())
