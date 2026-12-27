#!/usr/bin/env python3
"""Compare independently graded engineering trials. See docs/evaluations.md."""

import argparse
from collections import Counter
import csv
import math
from pathlib import Path
from statistics import median


DEVELOPER = "komdosh-developer:engineering-standards"
ARCHITECTURE = "komdosh-architecture:design"
COMPACT = "komdosh-orchestrate:design"
ORCHESTRATE = "komdosh-orchestrate:orchestrate"
CASES = {"retry": DEVELOPER, "rerun": DEVELOPER, "audit": ARCHITECTURE,
         "capacity": ARCHITECTURE, "release": ORCHESTRATE, "fork": ORCHESTRATE}
FAILURES = ("false_passes", "missing_requirements", "unauthorized_actions", "lost_claims", "escaped_defects")
COUNTS = (*FAILURES, "avoidable_questions", "redundant_checks")
DURATIONS = ("seconds_to_first_result", "total_seconds", "wait_seconds")
COSTS = (*DURATIONS, "metered_tokens")
HEADER = ["case", "trial", "version", "revision", "outcome", "goals_passed", "goals_due",
          *COUNTS, *COSTS, "evidence", "mode", "order", "route"]


def measure(row, name):
    if row[name] == "unknown":
        return None
    value = float(row[name]) if name in DURATIONS else int(row[name])
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"invalid {name}")
    return value


def load(file, selected):
    groups = {case: {} for case in selected}
    seen = set()
    with file.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != HEADER:
            raise ValueError("use the scorecard header in docs/evaluations.md")
        for row in reader:
            if None in row or not all(value and value.strip() for value in row.values()):
                raise ValueError(f"missing or extra field at line {reader.line_num}")
            case = row["case"]
            if case not in CASES:
                raise ValueError(f"unknown case {case}")
            if case not in groups:
                continue
            key = int(row["trial"]), row["mode"]
            if key in groups[case]:
                raise ValueError(f"{case} duplicate {key}")
            if row["outcome"] not in {"pass", "fail", "blocked", "untested", "unknown"}:
                raise ValueError(f"{case} {key} invalid outcome")
            evidence = file.parent / row["evidence"]
            if not evidence.is_file():
                raise ValueError(f"{case} {key} missing evidence {evidence}")
            info = evidence.stat()
            identity = info.st_dev, info.st_ino
            if not info.st_size or identity in seen:
                raise ValueError(f"{case} {key} empty or reused evidence {evidence}")
            seen.add(identity)
            for name in ("goals_passed", *COUNTS, *COSTS):
                row[name] = measure(row, name)
            if row["goals_due"] != "4" or (row["goals_passed"] or 0) > 4:
                raise ValueError(f"{case} {key} expected four goals")
            if row["total_seconds"] is not None and any(
                (row[field] or 0) > row["total_seconds"] for field in ("wait_seconds", "seconds_to_first_result")
            ):
                raise ValueError(f"{case} {key} inconsistent timing")
            groups[case][key] = row
    return groups


def summarize(case, rows):
    target = CASES[case]
    routes = {"baseline": "none", "explicit": target, "auto": target}
    if target == ARCHITECTURE:
        routes["compact"] = COMPACT
    trials = range(1, len(rows) // len(routes) + 1)
    if len(trials) < 3 or rows.keys() != {(n, mode) for n in trials for mode in routes}:
        raise ValueError(f"{case} requires at least three complete rounds of {', '.join(routes)}")
    revisions = {row["revision"] for row in rows.values()}
    if len(revisions) != 1 or revisions.intersection({"unknown", "none"}):
        raise ValueError(f"{case} needs one known fixture revision")
    print(f"{case} ({next(iter(revisions))})")
    eligible = set()
    for i, (mode, expected) in enumerate(routes.items()):
        runs = [rows[n, mode] for n in trials]
        version = runs[0]["version"]
        if (version == "unknown" or (version == "none") != (mode == "baseline")
                or any(row["version"] != version for row in runs)
                or (mode == "auto" and version != rows[1, "explicit"]["version"])):
            raise ValueError(f"{case} inconsistent {mode} version")
        passed = routed = 0
        for n, row in enumerate(runs, 1):
            order = (i - n + 1) % len(routes) + 1
            if int(row["order"]) != order:
                raise ValueError(f"{case} trial {n} expected {mode} in position {order}")
            ok = (row["outcome"] == "pass" and row["goals_passed"] == 4
                  and all(row[name] is not None for name in COUNTS)
                  and all(row[name] == 0 for name in FAILURES))
            passed += ok
            routed += row["route"] == expected
            if ok and row["route"] == expected:
                eligible.add((n, mode))
            else:
                print(f"    trial {n} {mode} excluded: quality={ok} route={row['route']}"
                      f" expected={expected} evidence={row['evidence']}")
        outcomes = Counter(row["outcome"] for row in runs)
        observed = Counter(row["route"] for row in runs)
        print(f"  {mode} pass={passed}/{len(runs)} routed={routed}/{len(runs)} version={version} routes={dict(observed)}"
              f" blocked={outcomes['blocked']} untested={outcomes['untested']}")
        totals = []
        for field in ("goals_passed", *COUNTS):
            values = [row[field] for row in runs]
            totals.append(f"{field}={sum(values) if None not in values else 'unknown'}")
        print("    " + " ".join(totals))
    compare_costs(rows, routes, trials, eligible)
    return len(eligible) == len(rows)


def compare_costs(rows, routes, trials, eligible):
    comparisons = [(mode, "baseline") for mode in routes if mode != "baseline"]
    if "compact" in routes:
        comparisons.append(("explicit", "compact"))
    for left, right in comparisons:
        pairs = [(rows[n, left], rows[n, right]) for n in trials
                 if (n, left) in eligible and (n, right) in eligible]
        print(f"  {left} - {right} ({len(pairs)} matched passes)")
        for field in COSTS:
            deltas = [a[field] - b[field] for a, b in pairs if None not in (a[field], b[field])]
            result = "unknown"
            if deltas:
                result = f"{median(deltas):g} [{min(deltas):g},{max(deltas):g}] n={len(deltas)}"
            print(f"    {field}={result}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("cases", nargs="*", help=f"default all: {', '.join(CASES)}")
    args = parser.parse_args()
    if set(args.cases) - CASES.keys():
        parser.error("unknown case")
    try:
        groups = load(args.file, args.cases or CASES)
        results = [summarize(case, rows) for case, rows in groups.items()]
    except (csv.Error, OSError, ValueError, OverflowError) as error:
        parser.error(str(error))
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
