#!/usr/bin/env python3
"""Generate an equally-spaced time sequence starting from a given time node.

Usage:
    gen_time_sequence 2026-08-20T10:04:54               # default interval 10m, 10 nodes
    gen_time_sequence 2026-08-20T10:04:54 --interval 2h
    gen_time_sequence 2026-08-20T10:04:54 --interval 15m --num 5
    gen_time_sequence 2026-08-20T10:04:54 --interval 1d --num 7 -h  # help
"""

import argparse
import re
import sys
from datetime import datetime, timedelta

# Interval suffix -> timedelta unit, for labels.
_UNITS = {
    "m": "minutes",
    "h": "hours",
    "d": "days",
}

DEFAULT_INTERVAL = "10m"
DEFAULT_NUM = 10


def parse_interval(spec):
    """Parse "10m" / "2h" / "1d" into a timedelta. Raises ValueError on bad spec."""
    m = re.fullmatch(r"(\d+)([mhd])", spec)
    if not m:
        raise ValueError(
            f"invalid --interval {spec!r}: expected <number><unit> with unit m (minutes), "
            f"h (hours) or d (days), e.g. 10m, 2h, 1d"
        )
    value = int(m.group(1))
    unit = m.group(2)
    return timedelta(**{_UNITS[unit]: value})


def main():
    parser = argparse.ArgumentParser(
        prog="gen_time_sequence",
        description="Generate an equally-spaced time sequence of N nodes starting from a given start time.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "start",
        metavar="START",
        help="start time node, ISO format YYYY-MM-DDTHH:MM:SS (e.g. 2026-08-20T10:04:54)",
    )
    parser.add_argument(
        "--interval",
        default=DEFAULT_INTERVAL,
        help="interval length: <n>m (minutes), <n>h (hours) or <n>d (days)",
    )
    parser.add_argument(
        "--num",
        type=int,
        default=DEFAULT_NUM,
        metavar="N",
        help="how many time nodes to output",
    )
    args = parser.parse_args()

    if args.num < 1:
        parser.error(f"--num must be >= 1, got {args.num}")

    try:
        start = datetime.fromisoformat(args.start)
    except ValueError as e:
        parser.error(f"invalid START {args.start!r}: {e}")

    try:
        step = parse_interval(args.interval)
    except ValueError as e:
        parser.error(str(e))

    # Equally-spaced sequence: start, start+step, ..., start+(num-1)*step.
    for k in range(args.num):
        print((start + k * step).strftime("%Y-%m-%dT%H:%M:%S"))

    return 0


if __name__ == "__main__":
    sys.exit(main())
