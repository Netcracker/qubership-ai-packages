"""Command line: ``python -m tally LOG`` prints the minutes per task and the total."""

import argparse
import sys

from tally.parse import parse_line


def main(argv=None):
    parser = argparse.ArgumentParser(prog="tally")
    parser.add_argument("log", help="a work log, one '<task> <duration>' per line")
    args = parser.parse_args(argv)
    totals = {}
    try:
        with open(args.log, encoding="utf-8") as log:
            for number, line in enumerate(log, 1):
                if not line.strip():
                    continue
                try:
                    task, minutes = parse_line(line)
                except ValueError as error:
                    print(f"tally: {args.log}:{number}: {error}", file=sys.stderr)
                    return 2
                totals[task] = totals.get(task, 0) + minutes
    except OSError as error:
        print(f"tally: {error}", file=sys.stderr)
        return 1
    for task in sorted(totals):
        print(f"{task}: {totals[task]} min")
    hours = sum(totals.values()) / 60
    print(f"total ≈ {hours:.1f} h")
    return 0
