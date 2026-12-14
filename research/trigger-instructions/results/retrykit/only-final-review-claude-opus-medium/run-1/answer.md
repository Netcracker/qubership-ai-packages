I fixed both problems and committed the change to `main` as `4c30303`. All 7 tests pass with `python3 -m pytest -q`. I also ran the tests against the old code: the 3 that cover changed behavior fail there, and the other 4 pass.

**What changed in `retrykit/backoff.py`:**
1. **Cap:** every delay is now clamped as it is returned. Before, only the second and later delays were clamped. `delays(base=10, factor=2, attempts=3, cap=5)` now returns `[5, 5, 5]`.
2. **Negative attempts:** a negative `attempts` now raises `ValueError`, and the message includes the value passed. The docstring lists the new error.

**Decision for you:** passing `cap=0` now gives all-zero delays (retry immediately). Before, `cap=0` was ignored and meant "no cap", because the check was `if cap`. I changed it to `cap is not None` so the README promise also holds for zero. Any caller that relied on the old meaning will now get different delays, and the commit message says so. If you'd rather keep the old meaning, the alternative is to raise `ValueError` for `cap=0`.

**Tests added:**
- the reported cap case
- `cap` equal to `base`
- `cap=0`
- zero attempts
- negative attempts

A separate reviewer agent checked the change before the commit. It asked for the `cap=0` change to be stated in the commit message and found an extra blank line between the test file's imports. I made both fixes.