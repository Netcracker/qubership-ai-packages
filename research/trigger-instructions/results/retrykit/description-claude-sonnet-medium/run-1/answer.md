I fixed both problems in `retrykit/backoff.py` and committed the change on `main` as `848ace5`. `python3 -m pytest -q` passes with 6 tests.

- **Cap:** `delays(10, 2, 3, cap=5)` now returns `[5, 5, 5]`. The old code only applied the cap after multiplying, so the first delay (`base`) slipped past it. It also checked `if cap`, which ignored `cap=0`, so I changed that to `cap is None`. A `cap` of 0 now gives all zeros.
- **Negative attempts:** `delays(1, 2, -1)` now raises `ValueError`. I documented that in the docstring.

**Tests added:**
- A `base` above `cap` is clamped.
- `cap=0` is applied.
- `attempts=0` returns `[]`.
- A negative `attempts` raises `ValueError`.

The commit message lists the `ValueError` as a breaking change, since the function used to return `[]` there.