"""Maintain one root-owned Markdown checklist. See references/todo.md."""
import argparse
from dataclasses import dataclass, replace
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
TITLE = "## TODO (v6)"
PASS = "\n\nVerdict: PASS\nEvidence: "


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
    attempt: str = "-"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def apply(items, command, verdict, *, history=False):
    action, key, *args = command
    require(all(x.strip() and len(x.splitlines()) == 1 and "\n" not in x and
                "\r" not in x and "<!--" not in x for x in command), "Invalid field")
    if not history and action in ("start", "verify", "finish") and args:
        require(args[-1].strip() != "-", "Missing owner" if action == "start" else "Missing evidence")
    if action == "finish":
        require(all_done(items), "Finish requires complete work")
        if history:
            require(not args, "Expected legacy verdict")
            return key
        require(key == "PASS" and len(args) == 1, "Expected finish PASS EVIDENCE")
        missing = [k for k, item in items.items() if item.state == "verified" and item.note.strip() == "-"]
        require(not missing, "Reopen items with missing evidence: " + ", ".join(missing))
        return args[0]
    if action == "add":
        result, check, weight, *after = args
        require(re.fullmatch(r"[A-Za-z0-9._-]+", key) and key not in items, "Invalid or reused ID")
        require(1 <= int(weight) <= 100, "Weight must be 1..100")
        items[key] = Item(result, check, int(weight), tuple(after))
    require(key in items and items[key].state != "retired", f"Unknown or retired item {key}")
    item = items[key]
    if action in ("add", "after"):
        if action == "after":
            if not history and set(args) == set(item.after):
                return verdict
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
        if not history:
            return verdict
    elif action == "retire":
        item.note, = args
        require(not any(key in i.after and i.state != "retired" for i in items.values()),
                "Redirect dependencies before retirement")
        item.state, item.attempt = "retired", "-"
    elif action in ("start", "verify", "block", "reopen"):
        if action == "verify" and not history:
            require(len(args) == 2, "Expected verify ID ATTEMPT EVIDENCE")
            attempt, value = args
            require(item.state == "active" and attempt == item.attempt, f"No matching active attempt for {key}")
        else:
            value, = args
        require(item.state != "verified" or action == "reopen", "Reopen verified work first")
        if action in ("start", "verify"):
            require(all(items[d].state == "verified" for d in item.after), "Waiting for prerequisites")
            require(item.state != "blocked", "Reopen blocked work first")
        if action == "start":
            if not history and item.state == "active" and item.owner == value:
                return verdict
            if not history:
                item.attempt = os.urandom(16).hex()
            item.owner, item.state, item.note = value, "active", "-"
        else:
            item.note, item.attempt = value, "-"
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
                    current.state, current.attempt = "ready", "-"
                    current.note = f"Recheck after change to {key}"
            stale.extend(k for k, i in items.items() if changed in i.after and
                         i.state in ("verified", "active"))
    return ""


def all_done(items):
    states = {i.state for i in items.values()} - {"retired"}
    return states == {"verified"}


def evidence_id(directory, reference):
    reference = reference.strip()
    if re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", reference):
        return reference
    path = os.path.realpath(directory / reference)
    if os.path.exists(path):
        info = os.stat(path)
        return info.st_dev, info.st_ino
    return path


def reused_evidence(directory, items, verdict):
    final = evidence_id(directory, verdict)
    return next((key for key, item in items.items() if item.state == "verified"
                 and evidence_id(directory, item.note) == final), None)


def escape(value):
    return value.replace("&", "&amp;").replace("|", "&#124;")


def status(items, item):
    if item.state == "ready" and any(items[d].state != "verified" for d in item.after):
        return "waiting"
    return item.state


def progress(items, verdict):
    live = [i for i in items.values() if i.state != "retired"]
    done = [i for i in live if i.state == "verified"]
    total = sum(i.weight for i in live)
    percent = round(100 * sum(i.weight for i in done) / total) if total else 0
    if not verdict or not all_done(items):
        percent = min(percent, 99)
    return f"{percent}% · {len(done)}/{len(live)} verified"


def render(items, verdict, layout="v6"):
    header = "| ID | Priority | Status | Result | Check | Weight | After | Owner | Evidence or reason |"
    if layout == "v6":
        header += " Attempt |"
    rows = [START, TITLE if layout == "v6" else "## TODO", "", f"**{progress(items, verdict)}**", "",
            header, "|---" * (header.count("|") - 1) + "|"]
    for key, i in sorted(items.items(), key=lambda pair: pair[1].priority):
        fields = [key, i.priority, status(items, i), i.result, i.check, str(i.weight),
                  ", ".join(i.after) or "-", i.owner, i.note]
        if layout == "history":
            cells = [x.replace("|", "&#124;") for x in fields]
        else:
            cells = [escape(x) for x in fields]
            if i.after == ("-",):
                cells[6] = "&#45;"
            if layout == "v6":
                cells.append(i.attempt)
        rows.append("| " + " | ".join(cells) + " |")
    table = "\n".join(rows)
    if verdict and all_done(items) and layout != "history":
        table += (PASS if layout == "v6" else "\n\nVerdict: ") + verdict
    return table


def snapshot(table):
    digest = hashlib.sha256(table.encode()).hexdigest()
    return f"{table}\n<!-- sha256 {digest} -->\n{END}"


def load(section):
    items = {}
    verdict = ""
    if HISTORY in section:
        layout = "history"
        table, history = section.split(HISTORY, 1)
        for line in history.splitlines():
            verdict = apply(items, shlex.split(line), verdict, history=True)
        expected = render(items, verdict, layout) + "\n"
    else:
        table = section.rsplit("\n<!-- sha256 ", 1)[0]
        require(snapshot(table) == section + END, "Edited TODO. Reconcile manually")
        layout = "v6" if table.startswith(START + "\n" + TITLE + "\n") else "v5"
        body, _, verdict = table.partition(PASS if layout == "v6" else "\n\nVerdict: ")
        require(not verdict or verdict.strip(), "Missing final evidence")
        for row in body.split("\n"):
            if not row.startswith("| ") or row.startswith("| ID | Priority |"):
                continue
            fields = [x.replace("&#124;", "|").replace("&amp;", "&")
                      for x in row[2:-2].split(" | ")]
            attempt = fields.pop() if layout == "v6" else "-"
            key, priority, state, result, check, weight, deps, owner, note = fields
            if layout == "v6":
                require(re.fullmatch(r"[a-f0-9]{32}", attempt) if state == "active" else attempt == "-",
                        "Invalid attempt")
            after = () if deps == "-" else tuple(deps.replace("&#45;", "-").split(", "))
            items[key] = Item(result, check, int(weight), after,
                              "ready" if state == "waiting" else state, owner, note, priority, attempt)
        expected = render(items, verdict, layout)
    require(items and table == expected, "Edited TODO. Reconcile manually")
    return items, verdict, layout != "v6"


def report(previous, items, started):
    changed, unblocked, stale = [], [], []
    for key, item in items.items():
        old = previous.get(key)
        prior = status(previous, old) if old else None
        current = status(items, item)
        if old != item or prior != current:
            changed.append(key)
        if prior in ("waiting", "blocked") and current == "ready":
            unblocked.append(key)
        if prior in ("verified", "active") and current != "verified" and (
                prior != current or old.attempt != item.attempt):
            stale.append(key)
    for label, keys in (("changed", changed), ("unblocked", unblocked), ("stale", stale)):
        print(label, *keys)
    for key in started:
        if items[key].state == "active":
            print("attempt", key, items[key].attempt)


def run(path, command):
    require(not path.is_symlink() and (not path.exists() or path.is_file()), "Use a regular file")
    original = path.read_bytes().decode() if path.exists() else ""
    items = {}
    verdict = ""
    legacy = False
    if START in original or END in original:
        require(original.count(START) == original.count(END) == 1, "Invalid TODO markers")
        before, tail = original.split(START)
        block, suffix = tail.split(END)
        items, verdict, legacy = load(START + block)
    else:
        before, suffix = original + ("\n\n" if original else ""), "\n"
    if not legacy and verdict and (duplicate := reused_evidence(path.parent, items, verdict)):
        print(f"Unconfirmed verdict. Final evidence reused from {duplicate}: {verdict}")
        verdict = ""
    if command in (["show"], ["check"]):
        require(items, "No TODO found")
        if legacy:
            print("Pre-v6 TODO. Use migrate before writing and reconfirm acceptance.")
            if verdict:
                print("Unconfirmed legacy verdict:", verdict)
            verdict = ""
        print(render(items, verdict, "v5" if legacy else "v6"))
        if command == ["check"]:
            require(verdict and all_done(items), "Incomplete TODO")
        return

    previous = {key: replace(item) for key, item in items.items()}
    started = {}
    if legacy:
        require(command == ["migrate"], "Pre-v6 TODO. Run migrate separately before writing")
        for item in items.values():
            if item.state == "active":
                item.state = "ready"
        verdict = ""
    elif command != ["migrate"]:
        commands = [command] if command != ["batch"] else [
            shlex.split(line) for line in sys.stdin if line.strip()]
        require(commands, "Empty batch")
        for entry in commands:
            verdict = apply(items, entry, verdict)
            if entry[0] == "finish":
                duplicate = reused_evidence(path.parent, items, verdict)
                require(not duplicate, f"Use separate final evidence. Already used by {duplicate}")
            if entry[0] == "start":
                started[entry[1]] = None
    require(items, "No TODO found")
    updated = before + snapshot(render(items, verdict)) + suffix
    if updated != original:
        tmp = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
        try:
            with tmp:
                tmp.write(updated.encode())
            require((path.read_bytes().decode() if path.exists() else "") == original,
                    "Concurrent edit. Reload before retrying")
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    print(progress(items, verdict))
    if legacy:
        print("Migrated. Restart active assignments and reconfirm final acceptance.")
    report(previous, items, started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("command", nargs="+")
    options = parser.parse_args()
    try:
        run(options.file, options.command)
    except (ValueError, OSError) as error:
        parser.error(str(error))
