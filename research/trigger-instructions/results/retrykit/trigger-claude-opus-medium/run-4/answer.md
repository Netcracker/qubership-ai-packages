I fixed both bugs and committed the change on `main` as `e24544d`. `python3 -m pytest -q` passes all 6 tests, and the three new tests that check the fixes fail on the old code.

**The fixes, in `retrykit/backoff.py`:**
- **First delay over `cap`:** the first delay is now capped like the later ones, so `delays(10, 2, 3, cap=5)` returns `[5, 5, 5]`.
- **Negative `attempts`:** it now raises `ValueError: attempts must be at least 0, got -1`. Zero attempts still returns `[]`.

**One extra behavior change you should know about:** the old code checked `if cap`, which treats `cap=0` the same as "no cap". I changed the check to `cap is not None`, so `delays(1, 2, 3, cap=0)` now returns `[0, 0, 0]` where it used to return `[1, 2, 4]`. That makes the README's promise hold for 0 as well. The catch is that any caller passing `cap=0` now gets no wait between retries. The commit message says this, and I can split it into its own commit if you'd rather.

**Tests added to `tests/test_backoff.py`:** a cap below `base`, `cap=0`, zero attempts, and negative attempts.

**Docs:** the docstring now has a `Raises:` section, and I added one sentence to the README about the `ValueError`.

**Review:** the required final review in a separate agent found one problem in my first version. It capped only the value it returned, so the running delay kept growing. `delays(1, 2, 200000, cap=30)` took about 1.4 s instead of about 0.017 s. I now cap the running delay too, and that call is back to about 0.017 s.