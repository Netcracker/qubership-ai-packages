# Checks

## Round 1, target f6b1d4861745b29ccf872be5dc4b944797c07444
- `PYTHONDONTWRITEBYTECODE=1 /Users/vlsi/miniconda3/bin/python3 -m pytest -q -p no:cacheprovider`: 9 passed, exit 0.
  The specified `python3 -m pytest -q` could not run: the default `python3` has no pytest module.
- Build: none (pure Python). Diff coverage and mutation testing: not configured, skipped.
- After the round 1 fixes: same pytest command, 15 passed, exit 0.
- teeth.py --all on the round 1 fixes: F-001, F-002, F-003 each newly fail their named tests when reverted.
- Formatter: the project configures none, skipped.

## Round 2, target cccd493e741ce7b7b36d80d9e540007d08b1ad13
- Same pytest command: 15 passed, exit 0 (run on this tree after the round 1 fixes; no input changed since).
- After the round 2 fixes: same pytest command, 18 passed, exit 0. teeth.py --all: all six reverts fail their named tests.

## Round 3, target 35f0da4f650af5ad3443f625d4125225246ccca5
- Same pytest command: 18 passed, exit 0 (run on this tree after the round 2 fixes; no input changed since).

## Round 4, target f1fd8d2b88ce0d35d6161a94a8fdb7336d94800f
- After the final-review edits: same pytest command, 21 passed, exit 0. teeth.py --all: all seven reverts fail their named tests.

## Handoff, final tree (same as round 4 target f1fd8d2)
- `PYTHONDONTWRITEBYTECODE=1 /Users/vlsi/miniconda3/bin/python3 -m pytest -q -p no:cacheprovider`: 21 passed, exit 0.
- `python3 -m pytest -q`: still cannot run, the default python3 has no pytest module (environment, not the change).
- §6a: no deferred prose findings; the page_range docstring was checked against the code.
- final-review (second pass): no findings.
