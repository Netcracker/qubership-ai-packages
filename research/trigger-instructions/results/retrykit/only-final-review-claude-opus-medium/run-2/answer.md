I fixed both problems and committed the change to `main` as `09b230e`. All 7 tests pass with `python3 -m pytest -q`.

**What changed in `retrykit/backoff.py`:**
1. **Cap:** The first delay is now capped too, so `delays(base=10, factor=2, attempts=3, cap=5)` returns `[5, 5, 5]`. One more change in behavior: the old code treated `cap=0` as if no cap were given. Now any cap that is not `None` applies, so `cap=0` gives all zeros.
2. **Negative attempts:** `delays(1, 2, -1)` now raises `ValueError("attempts must not be negative, got -1")`. Zero attempts still returns `[]`.

I updated the docstring to match, and the README's promise about `cap` is now true as written.

**New tests:** a base above the cap, a cap equal to the base, a cap of zero, zero attempts, and negative attempts. The three tests for the reported bugs and the `cap=0` case fail on the old code and pass now.

**From the final review:** My first version stopped capping the running value between steps. The returned delays were still correct, but the internal value kept growing, which was about 80x slower at 200,000 attempts. I put the cap on the running value back before committing.