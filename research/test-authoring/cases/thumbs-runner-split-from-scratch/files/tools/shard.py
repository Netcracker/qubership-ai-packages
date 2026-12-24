"""How CI splits the suite: every test id (module.Class.method) goes to the worker with the least recorded time.

A worker runs its share with ``python -m unittest <ids>`` and is stopped at BUDGET_S seconds. The durations come from
ci/timings.json, which CI rewrites after each run on the CI hosts.
"""

import json
import os
import sys
import unittest

WORKERS = 4
BUDGET_S = 300


def test_ids(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from test_ids(item)
        else:
            yield item.id()


def plan(ids, timings):
    workers = [[0.0, []] for _ in range(WORKERS)]
    for test_id in sorted(ids, key=lambda i: -timings.get(i, 1.0)):
        worker = min(workers, key=lambda w: w[0])
        worker[0] += timings.get(test_id, 1.0)
        worker[1].append(test_id)
    return workers


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "ci", "timings.json")) as f:
        timings = json.load(f)
    ids = list(test_ids(unittest.defaultTestLoader.discover(os.path.join(root, "tests"), top_level_dir=root)))
    for n, (total, share) in enumerate(plan(ids, timings), 1):
        print(f"worker {n}: {total:.0f} s planned, budget {BUDGET_S} s: {' '.join(share) or '-'}")
    sys.exit(0)
