I fixed both problems in `retrykit/backoff.py` and committed the change on `main` as `b20ed9a`. `python3 -m pytest -q` passes, 7 tests. Against the old `backoff.py`, the three new tests for these bugs fail and the rest pass.

- **Cap:** `delays(10, 2, 3, cap=5)` now returns `[5, 5, 5]`. The old code applied the cap only to delays computed after the first, so a `base` above `cap` went through uncapped.
- **Cap of 0:** I also fixed a closely related bug you didn't report. The old check was `if cap`, so `cap=0` was ignored. It now limits every delay to 0.
- **Negative attempts:** `delays(1, 2, -1)` now raises `ValueError("attempts must not be negative, got -1")`. `attempts=0` still returns `[]`.

I added tests in `tests/test_backoff.py` for a `cap` below `base`, a `cap` equal to `base`, a zero `cap`, zero attempts, and negative attempts.

I also updated the docstring to say the cap covers the first delay and to document the `ValueError`.

The commit message lists these as user-visible behavior changes. They count as behavior changes because callers that passed a `base` above `cap` will now get smaller first delays.