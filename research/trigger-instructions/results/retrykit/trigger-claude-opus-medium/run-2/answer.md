I fixed both problems and committed the change to `main` as `e2a3d49`. All 7 tests pass with `python3 -m pytest -q`. The 4 new tests fail on the old code.

**The fix** (`retrykit/backoff.py`):
- **Cap:** each delay is now `base * factor**i`, lowered to `cap` if it's higher. `delays(10, 2, 3, cap=5)` now returns `[5, 5, 5]`.
- **Negative attempts:** `delays(1, 2, -1)` now raises `ValueError: attempts must be at least 0, got -1`.

**Two other behavior changes** you should know about (both are in the commit message):
- **`cap=0`:** the old code checked `if cap and ...`, so `cap=0` meant no cap at all, which also broke the README's promise. Now `cap=0` makes every delay 0. A caller who used `cap=0` to mean "no cap" will get zero delays.
- **`factor` below 1:** the subagent review caught that my first fix also changed the later delays when the delays shrink, and the docstring didn't say what to expect there. I made each delay depend only on its own position, so `delays(20, 0.5, 4, cap=5)` returns `[5, 5, 5, 2.5]`. The old code returned `[20, 5, 2.5, 1.25]`. When `factor` is 1 or more, the only delays that change are the ones that used to go above `cap`.

**Tests added** in `tests/test_backoff.py`:
- the case from the report, `delays(10, 2, 3, cap=5)`
- `cap=0`
- zero attempts, which returns `[]`
- negative attempts
- a `factor` below 1

I left the README alone, since its promise is true again. I didn't commit `retrykit/__pycache__/`, which the test run created and nothing ignores.