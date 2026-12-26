"""Check one optimization trial. Use positive gains in one unit, or 'unknown' for missing measurements."""
import argparse
from decimal import Decimal, InvalidOperation


def amount(value):
    if value == "unknown":
        return value
    try:
        number = Decimal(value)
    except InvalidOperation:
        raise ValueError(value)
    if not number.is_finite() or number < 0:
        raise ValueError(value)
    return number


def decide(args):
    if args.remaining == 0 or args.stop == "fired":
        return 1, "STOP budget exhausted or stop rule fired"
    if args.gap == 0:
        return 1, "STOP verify the outcome"
    if "unknown" in (args.gap, args.ceiling, args.minimum, args.stop):
        return 1, "MEASURE missing gap, ceiling, minimum or stop evidence"
    if args.ceiling < (args.minimum or args.gap):
        return 1, "STOP insufficient gain"
    if args.ceiling < args.gap:
        return 0, "TRIAL partial gain only"
    return 0, "TRIAL full gap plausible"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gap", type=amount, required=True, help="remaining improvement to reach the goal")
    parser.add_argument("--ceiling", type=amount, required=True, help="maximum gain on matched inputs")
    parser.add_argument("--minimum", type=amount,
                        help="justified useful gain for a partial step (default: gap)")
    parser.add_argument("--remaining", type=int, required=True, help="trials left including this one")
    parser.add_argument("--stop", choices=("clear", "fired", "unknown"), required=True)
    args = parser.parse_args()
    if args.remaining < 0 or args.minimum == 0:
        parser.error("Use a nonnegative trial count and a positive minimum")
    code, decision = decide(args)
    print(decision)
    raise SystemExit(code)
