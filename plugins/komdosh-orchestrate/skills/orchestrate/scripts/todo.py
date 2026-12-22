"""Maintain one root-owned Markdown checklist. See references/todo.md."""
import argparse
from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import re
import shlex
import sys
import tempfile


START = "<!-- komdosh-todo -->"
END = "<!-- /komdosh-todo -->"
HISTORY = "\n### TODO history\n\n"


@dataclass
class Item:
    result: str
    check: str
    weight: int
    after: tuple
    state: str = "ready"
    owner: str = "-"
    note: str = "-"
    priority: str = "P1"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def apply(items, command):
    action, key, *args = command
    require(all(x.strip() and len(x.splitlines()) == 1 and "\n" not in x and
                "\r" not in x and "<!--" not in x for x in command), "Invalid field")
    if action == "finish":
        require(not args and all_done(items), "Finish requires complete work and one verdict")
        return
    if action == "add":
        result, check, weight, *after = args
        require(re.fullmatch(r"[A-Za-z0-9._-]+", key) and key not in items, "Invalid or reused ID")
        require(1 <= int(weight) <= 100, "Weight must be 1..100")
        items[key] = Item(result, check, int(weight), tuple(after))
    require(key in items and items[key].state != "retired", f"Unknown or retired item {key}")
    item = items[key]
    if action in ("add", "after"):
        if action == "after":
            item.after = tuple(args)
        pending = list(item.after)
        seen = set()
        while pending:
            dep = pending.pop()
            require(dep in items and items[dep].state != "retired", f"Missing prerequisite {dep}")
            require(dep != key, "Dependency cycle")
            if dep not in seen:
                seen.add(dep)
                pending.extend(items[dep].after)
    elif action == "priority":
        item.priority, = args
        require(re.fullmatch(r"P[0-9]", item.priority), "Expected P0..P9")
    elif action == "retire":
        item.note, = args
        require(not any(key in i.after and i.state != "retired" for i in items.values()),
                "Redirect dependencies before retirement")
        item.state = "retired"
    elif action in ("start", "verify", "block", "reopen"):
        value, = args
        require(item.state != "verified" or action == "reopen", "Reopen verified work first")
        if action in ("start", "verify"):
            require(all(items[d].state == "verified" for d in item.after), "Waiting for prerequisites")
            require(item.state != "blocked", "Reopen blocked work first")
        if action == "start":
            item.owner, item.state, item.note = value, "active", "-"
        else:
            item.note = value
            item.state = {"verify": "verified", "block": "blocked", "reopen": "ready"}[action]
    else:
        raise ValueError(f"Unknown action {action}")

    if action in ("reopen", "after"):
        stale = [key]
        while stale:
            changed = stale.pop()
            if action == "after" or changed != key:
                current = items[changed]
                if current.state in ("verified", "active"):
                    current.state, current.note = "ready", f"Recheck after change to {key}"
            stale.extend(k for k, i in items.items() if changed in i.after and
                         i.state in ("verified", "active"))


def all_done(items):
    states = {i.state for i in items.values()} - {"retired"}
    return states == {"verified"}


def escape(value):
    return value.replace("&", "&amp;").replace("|", "&#124;")


def render(items, verdict, legacy=False):
    live = [i for i in items.values() if i.state != "retired"]
    done = [i for i in live if i.state == "verified"]
    total = sum(i.weight for i in live)
    percent = round(100 * sum(i.weight for i in done) / total) if total else 0
    complete = all_done(items) and bool(verdict)
    if not complete:
        percent = min(percent, 99)
    rows = [START, "## TODO", "", f"**{percent}% · {len(done)}/{len(live)} verified**", "",
            "| ID | Priority | Status | Result | Check | Weight | After | Owner | Evidence or reason |",
            "|---|---|---|---|---|---|---|---|---|"]
    for key, i in sorted(items.items(), key=lambda pair: pair[1].priority):
        status = i.state
        if status == "ready" and any(items[d].state != "verified" for d in i.after):
            status = "waiting"
        fields = [key, i.priority, status, i.result, i.check, str(i.weight),
                  ", ".join(i.after) or "-", i.owner, i.note]
        if legacy:
            cells = [x.replace("|", "&#124;") for x in fields]
        else:
            cells = [escape(x) for x in fields]
            if i.after == ("-",):
                cells[6] = "&#45;"
        rows.append("| " + " | ".join(cells) + " |")
    if complete and not legacy:
        rows.extend(["", "Verdict: " + verdict])
    return "\n".join(rows), complete


def snapshot(table):
    digest = hashlib.sha256(table.encode()).hexdigest()
    return f"{table}\n<!-- sha256 {digest} -->\n{END}"


def load(section):
    items = {}
    verdict = ""
    if HISTORY in section:
        table, history = section.split(HISTORY, 1)
        for line in history.splitlines():
            entry = shlex.split(line)
            apply(items, entry)
            verdict = entry[1] if entry[0] == "finish" else ""
        expected = render(items, verdict, legacy=True)[0] + "\n"
    else:
        table = section.rsplit("\n<!-- sha256 ", 1)[0]
        require(snapshot(table) == section + END, "Edited TODO. Reconcile manually")
        body, _, verdict = table.partition("\n\nVerdict: ")
        for row in body.split("\n"):
            if not row.startswith("| ") or row.startswith("| ID | Priority |"):
                continue
            fields = [x.replace("&#124;", "|").replace("&amp;", "&")
                      for x in row[2:-2].split(" | ")]
            key, priority, state, result, check, weight, deps, owner, note = fields
            after = () if deps == "-" else tuple(deps.replace("&#45;", "-").split(", "))
            items[key] = Item(result, check, int(weight), after,
                              "ready" if state == "waiting" else state, owner, note, priority)
        expected = render(items, verdict)[0]
    require(items and table == expected, "Edited TODO. Reconcile manually")
    return items, verdict


def run(path, command):
    require(not path.is_symlink() and (not path.exists() or path.is_file()), "Use a regular file")
    original = path.read_bytes().decode() if path.exists() else ""
    items = {}
    verdict = ""
    if START in original or END in original:
        require(original.count(START) == original.count(END) == 1, "Invalid TODO markers")
        before, tail = original.split(START)
        block, suffix = tail.split(END)
        items, verdict = load(START + block)
    else:
        before, suffix = original + ("\n\n" if original else ""), "\n"
    if command not in (["show"], ["check"], ["compact"]):
        commands = [command] if command != ["batch"] else [
            shlex.split(line) for line in sys.stdin if line.strip()]
        require(commands, "Empty batch")
        for entry in commands:
            apply(items, entry)
            verdict = entry[1] if entry[0] == "finish" else ""
    require(items, "No TODO found")
    table, complete = render(items, verdict)
    if command not in (["show"], ["check"]):
        updated = before + snapshot(table) + suffix
        tmp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
        try:
            with tmp:
                tmp.write(updated.encode())
            require((path.read_bytes().decode() if path.exists() else "") == original,
                    "Concurrent edit. Reload before retrying")
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    print(table)
    if command == ["check"]:
        require(complete, "Incomplete TODO")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("command", nargs="+")
    options = parser.parse_args()
    try:
        run(options.file, options.command)
    except (ValueError, OSError) as error:
        parser.error(str(error))
