I fixed both problems and committed the change on `main` as `624219b`. `python3 -m pytest -q` passes all 6 tests. I also ran the new tests against the old code, and 3 of them fail there, so they do catch the bugs.

**Changes in `retrykit/backoff.py`:**
- **Cap:** the old code applied `cap` only after adding a delay to the list, so a `base` larger than `cap` came back unchanged. It's now applied before each delay is added, so `delays(base=10, factor=2, attempts=3, cap=5)` returns `[5, 5, 5]`.
- **One extra fix:** the old check `if cap` treated `cap=0` as "no cap", so `delays(1, 2, 3, cap=0)` returned `[1, 2, 4]`. It now checks `cap is not None`, so a cap of 0 limits every delay to 0.
- **Negative attempts:** `delays(1, 2, -1)` now raises `ValueError("attempts must not be negative, got -1")`. I added this to the docstring.

**New tests in `tests/test_backoff.py`:**
- a `base` above `cap` (the reported case)
- `cap=0`
- negative attempts raising `ValueError` (the reported case)
- zero attempts returning `[]`, to show the new check only rejects negative numbers