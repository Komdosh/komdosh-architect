"""Maintain one root-owned Markdown checklist. See references/todo.md."""
import argparse
from dataclasses import dataclass, field, replace
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import stat
import sys
import tempfile


START = "<!-- komdosh-todo -->"
END = "<!-- /komdosh-todo -->"
HISTORY = "\n### TODO history\n\n"
TITLES = {"v6": "## TODO (v6)", "v7": "## TODO (v7)"}
FINAL = "\n\nFinal: "
PASS = "\n\nVerdict: PASS\nEvidence: "
DIGEST = "\nSHA256: "
MAX_REPORT = 1024 * 1024
URI_SCHEME = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*:")
NON_TESTERS = {"root", "author", "implementer", "self", "komdosh-implementer",
               "komdosh-backend-implementer", "main", "-"}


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


@dataclass(frozen=True)
class Final:
    assignment: dict = field(default_factory=dict)
    file: str = ""
    digest: str = ""


def require(condition, message):
    if not condition:
        raise ValueError(message)


def apply(items, command, verdict, *, history=False):
    action, key, *args = command
    require(all(x.strip() and len(x.splitlines()) == 1 and "\n" not in x and
                "\r" not in x and "<!--" not in x for x in command), "Invalid field")
    if not history and action in ("start", "verify", "finish") and args:
        require(args[-1].strip() != "-", "Missing owner" if action == "start" else "Missing evidence")
    if action in ("start-final", "finish"):
        require(all_done(items), "Final acceptance requires complete work")
        if history:
            require(action == "finish" and not args, "Expected legacy verdict")
            return Final(file=key)
        missing = [k for k, item in items.items() if item.state == "verified" and item.note.strip() == "-"]
        require(not missing, "Reopen items with missing evidence: " + ", ".join(missing))
        if action == "start-final":
            require(len(args) == 2 and all(x.strip() != "-" for x in args),
                    "Expected start-final TESTER CANDIDATE STAGE")
            require(key.strip().casefold() not in NON_TESTERS, "Assign an independent tester")
            return Final(dict(tester=key, candidate=args[0], stage=args[1], attempt=os.urandom(16).hex()))
        require(key == "PASS" and len(args) == 1, "Expected finish PASS FILE")
        reference = args[0].strip()
        require(verdict.assignment and (not verdict.file or verdict.file == reference),
                "Run start-final before accepting a new report")
        return replace(verdict, file=reference)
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
    return Final()


def all_done(items):
    states = {i.state for i in items.values()} - {"retired"}
    return states == {"verified"}


def evidence_id(directory, reference):
    reference = reference.strip()
    if URI_SCHEME.match(reference):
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


def unique_fields(pairs):
    fields = dict(pairs)
    require(len(fields) == len(pairs), "Duplicate report field")
    return fields


def validate_final(directory, items, verdict):
    duplicate = reused_evidence(directory, items, verdict.file)
    require(not duplicate, f"Use separate final evidence. Already used by {duplicate}")
    if not verdict.assignment:  # Existing v6 PASS predates final assignments.
        return verdict
    path = directory.resolve() / verdict.file
    require(not URI_SCHEME.match(verdict.file) and ".." not in path.parts
            and Path(os.path.realpath(path)) == path, "Use a plain local path without links or '..'")
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "Use a regular file without hard links")
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        require(os.path.samestat(info, os.fstat(stream.fileno())), "Report replaced while opening")
        raw = stream.read(MAX_REPORT + 1)
    require(len(raw) <= MAX_REPORT, "Final report exceeds 1 MiB")
    digest = hashlib.sha256(raw).hexdigest()
    require(not verdict.digest or digest == verdict.digest, "Final report changed")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
    require(isinstance(data, dict), "Expected a JSON report object")
    evidence = data.pop("evidence", None)
    require(isinstance(evidence, str) and evidence.strip().encode("utf-8") not in (b"", b"-"),
            "Missing final evidence")
    require(data == dict(verdict.assignment, verdict="PASS", scope="whole-task"),
            "Expected whole-task PASS for the current final assignment")
    return replace(verdict, digest=digest)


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
    if not verdict.file or not all_done(items):
        percent = min(percent, 99)
    return f"{percent}% · {len(done)}/{len(live)} verified"


def render(items, verdict, layout="v7"):
    header = "| ID | Priority | Status | Result | Check | Weight | After | Owner | Evidence or reason |"
    if layout in TITLES:
        header += " Attempt |"
    rows = [START, TITLES.get(layout, "## TODO"), "", f"**{progress(items, verdict)}**", "",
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
            if layout in TITLES:
                cells.append(i.attempt)
        rows.append("| " + " | ".join(cells) + " |")
    table = "\n".join(rows)
    if verdict.assignment:
        table += FINAL + json.dumps(verdict.assignment, ensure_ascii=False)
    if verdict.file and all_done(items) and layout != "history":
        table += (PASS if layout in TITLES else "\n\nVerdict: ") + verdict.file
        if verdict.digest:
            table += DIGEST + verdict.digest
    return table


def snapshot(table):
    digest = hashlib.sha256(table.encode()).hexdigest()
    return f"{table}\n<!-- sha256 {digest} -->\n{END}"


def load(section):
    items = {}
    verdict = Final()
    if HISTORY in section:
        layout = "history"
        table, history = section.split(HISTORY, 1)
        for line in history.splitlines():
            verdict = apply(items, shlex.split(line), verdict, history=True)
        expected = render(items, verdict, layout) + "\n"
    else:
        table = section.rsplit("\n<!-- sha256 ", 1)[0]
        require(snapshot(table) == section + END, "Edited TODO. Reconcile manually")
        layout = next((version for version, title in TITLES.items()
                       if table.startswith(f"{START}\n{title}\n")), "v5")
        body, _, reference = table.partition(PASS if layout in TITLES else "\n\nVerdict: ")
        if layout == "v7":
            body, _, assignment = body.partition(FINAL)
            reference, _, digest = reference.partition(DIGEST)
            require(not reference or (assignment and re.fullmatch(r"[a-f0-9]{64}", digest)),
                    "Missing final assignment or digest")
            if assignment:
                data = json.loads(assignment, object_pairs_hook=unique_fields)
                require(isinstance(data, dict) and set(data) == {"tester", "candidate", "stage", "attempt"}
                        and all(isinstance(x, str) and x.strip() not in ("", "-") for x in data.values())
                        and data["tester"].strip().casefold() not in NON_TESTERS
                        and re.fullmatch(r"[0-9a-f]{32}", data["attempt"]), "Invalid final assignment")
                verdict = Final(data, reference, digest)
        else:
            verdict = Final(file=reference)
        require(not reference or reference.strip(), "Missing final evidence")
        for row in body.split("\n"):
            if not row.startswith("| ") or row.startswith("| ID | Priority |"):
                continue
            fields = [x.replace("&#124;", "|").replace("&amp;", "&")
                      for x in row[2:-2].split(" | ")]
            attempt = fields.pop() if layout in TITLES else "-"
            key, priority, state, result, check, weight, deps, owner, note = fields
            if layout in TITLES:
                require(re.fullmatch(r"[a-f0-9]{32}", attempt) if state == "active" else attempt == "-",
                        "Invalid attempt")
            after = () if deps == "-" else tuple(deps.replace("&#45;", "-").split(", "))
            items[key] = Item(result, check, int(weight), after,
                              "ready" if state == "waiting" else state, owner, note, priority, attempt)
        expected = render(items, verdict, layout)
    require(items and table == expected, "Edited TODO. Reconcile manually")
    return items, verdict, layout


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
    verdict = Final()
    layout = "v7"
    if START in original or END in original:
        require(original.count(START) == original.count(END) == 1, "Invalid TODO markers")
        before, tail = original.split(START)
        block, suffix = tail.split(END)
        items, verdict, layout = load(START + block)
    else:
        before, suffix = original + ("\n\n" if original else ""), "\n"
    if layout in TITLES and verdict.file:
        try:
            validate_final(path.parent, items, verdict)
        except (ValueError, OSError, RecursionError) as error:
            print(f"Unconfirmed verdict. {error}")
            verdict = Final()
    if command in (["show"], ["check"]):
        require(items, "No TODO found")
        if layout not in TITLES:
            print("Pre-v6 TODO. Use migrate before writing and reconfirm acceptance.")
            if verdict.file:
                print("Unconfirmed legacy verdict:", verdict.file)
            verdict = Final()
        print(render(items, verdict, layout if layout in TITLES else "v5"))
        if command == ["check"]:
            require(verdict.file and all_done(items), "Incomplete TODO")
        return

    previous = {key: replace(item) for key, item in items.items()}
    started = {}
    started_final = False
    if layout != "v7":
        require(command == ["migrate"], "Pre-v7 TODO. Run migrate separately before writing")
        for item in items.values():
            if item.state == "active":
                item.state, item.attempt = "ready", "-"
        verdict = Final()
    elif command != ["migrate"]:
        commands = [command] if command != ["batch"] else [
            shlex.split(line) for line in sys.stdin if line.strip()]
        require(commands, "Empty batch")
        for entry in commands:
            verdict = apply(items, entry, verdict)
            if entry[0] == "finish" and not verdict.digest:
                verdict = validate_final(path.parent, items, verdict)
            if entry[0] == "start-final":
                started_final = True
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
    if layout != "v7":
        print("Migrated. Restart active assignments and reconfirm final acceptance.")
    report(previous, items, started)
    if started_final and verdict.assignment:
        print("attempt FINAL", verdict.assignment["attempt"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("command", nargs="+")
    options = parser.parse_args()
    try:
        run(options.file, options.command)
    except (ValueError, OSError, RecursionError) as error:
        parser.error(str(error))
