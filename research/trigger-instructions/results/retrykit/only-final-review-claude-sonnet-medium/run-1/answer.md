I fixed both problems in `retrykit/backoff.py` and committed them on `main` as `e39c524`. All 7 tests pass with `python3 -m pytest -q`.

- **Cap:** `delays` now applies `cap` to every delay, including the first. `delays(10, 2, 3, cap=5)` returns `[5, 5, 5]`.
- **Negative attempts:** `delays(1, 2, -1)` now raises `ValueError`. The docstring documents this.
- **`cap=0` (not in your report):** the old check `if cap and ...` ignored `cap=0`. I changed it to `cap is not None`, so `cap=0` now caps every delay at 0. This is a behavior change for any caller who passed `cap=0`. The commit message says so.
- **Tests:** I added tests for the first-delay cap, a delay equal to `cap`, `cap=0`, `attempts=0` and negative attempts.

I ran `final-review` in a fresh subagent, as `CLAUDE.md` requires. It found nothing substantive. Its two minor points were that the commit message should mention `cap=0` (done) and that I hadn't shown the new tests failing on the old code. I didn't run the tests against the old code. The reviewer read the old code and expects the three new tests for the reported bugs and `cap=0` to fail on it.