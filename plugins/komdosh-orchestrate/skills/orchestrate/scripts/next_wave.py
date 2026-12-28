"""Read-only advice for one contested resource, priority and deadline class."""
import argparse
import json
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--capacity", type=int, required=True, help="usable peak units in this pool")
    parser.add_argument("--free", type=int, required=True, help="units available after existing work")
    parser.add_argument("--since", type=int, required=True,
                        help="Unix seconds at start, last acceptance or last review, whichever is latest")
    for kind in ("finish", "unblock", "new"):
        parser.add_argument("--" + kind, action="append", nargs=2, metavar=("ID", "UNITS"), default=[])
    args = parser.parse_args()
    if args.capacity <= 0 or not 0 <= args.free <= args.capacity:
        parser.error("Expected positive capacity and 0 <= free <= capacity")
    now = int(time.time())
    if not 0 <= args.since <= now:
        parser.error("Expected a past or current Unix timestamp")

    seen = set()
    fit, wait, oversize = [], [], []
    free = args.free
    for key, raw in args.finish + args.unblock + args.new:
        if not key.strip() or key in seen:
            parser.error("Use distinct nonempty job IDs")
        seen.add(key)
        try:
            units = int(raw)
        except ValueError:
            parser.error("Expected integer demand")
        if units <= 0:
            parser.error("Expected positive demand")
        if units > args.capacity:
            oversize.append(key)
        elif wait or units > free:
            # Backfilling behind a feasible group can keep it waiting forever.
            wait.append(key)
        else:
            fit.append(key)
            free -= units
    print(json.dumps(dict(fit=fit, wait=wait, oversize=oversize, review=now - args.since >= 20 * 60)))


if __name__ == "__main__":
    main()
