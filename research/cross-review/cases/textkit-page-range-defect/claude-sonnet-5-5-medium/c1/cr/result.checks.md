# Checks
## Round 1 — target: HEAD 44991dc (base 5c64077)
- `python3 -m pytest -q` : 9 passed (exit 0)
- build/formatter/diff-coverage: none configured (skipped)

## Round 2 — target: working tree after round-1 fixes
- `python3 -m pytest -q` : 17 passed (exit 0)
- Round-1 hand mutations (4) each fail >=1 test; baseline restored, 17 passed.
- No formatter/build/diff-coverage configured (skipped). No pre-existing failures.

## Round 3 — target: working tree after the docstring edit (F-005, 6a)
- `python3 -m pytest -q` : 17 passed (exit 0)
- Docstring claim probe: page_range(10,0,5), (0,1,5), (10,1,0), (-1,1,5) all raise ValueError (covered by tests / page_count).

## Round 4 — target: working tree after round-3 test additions (F-006, F-007)
- `python3 -m pytest -q` : 19 passed (exit 0)
- Round-3 hand mutations (3) each fail >=1 test; baseline restored, 19 passed.
- No formatter/build/diff-coverage configured (skipped).
