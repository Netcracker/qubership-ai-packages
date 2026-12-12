I fixed both problems and committed the change on `main` as `6c949c5`. All 6 tests pass with `python3 -m pytest -q`.

**Changes in `retrykit/backoff.py`:**
1. **Cap:** the function only capped the next computed delay, so the first delay (`base`) was never checked. It now caps every delay before adding it, so `delays(base=10, factor=2, attempts=3, cap=5)` returns `[5, 5, 5]`.
2. **Negative attempts:** a negative `attempts` now raises `ValueError`. Zero attempts still returns `[]`.

**Also changed:** the old check was `if cap and ...`, which treated `cap=0` as "no cap". It's now `cap is not None`, so `cap=0` gives all-zero delays. The commit message mentions this.

**New tests in `tests/test_backoff.py`:**
- a base larger than the cap
- a cap equal to the base
- zero attempts
- negative attempts