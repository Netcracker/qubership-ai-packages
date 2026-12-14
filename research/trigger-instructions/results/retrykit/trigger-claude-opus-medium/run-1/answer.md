I fixed both problems and committed the change on `main` as `6097e58`. All 7 tests pass with `python3 -m pytest -q`.

**The fixes** (`retrykit/backoff.py`):
1. **Cap:** the old code added each delay to the result before checking the cap, so the first delay was never capped. Now every delay is capped with `min(d, cap)`, so `delays(10, 2, 3, cap=5)` returns `[5, 5, 5]`.
2. **Negative attempts:** `delays(1, 2, -1)` now raises `ValueError: attempts must be at least 0, got -1`. Zero attempts still returns `[]`.

**A related bug I also fixed:** the old check was `if cap`, so `cap=0` was ignored and `delays(1, 2, 3, cap=0)` returned `[1, 0, 0]`, breaking the same README promise. The check is now `cap is not None`, so that call returns `[0, 0, 0]`. This changes behavior beyond what was reported; tell me if you'd rather `cap=0` keep meaning "no cap".

**Tests** (`tests/test_backoff.py`): I added five tests:
- cap below `base`
- cap equal to `base`
- `cap=0`
- zero attempts
- negative attempts

Three of them (cap below `base`, `cap=0`, negative attempts) fail on the old code and pass with the fix. The other two pass either way, which shows those cases worked before and still do.

**Docs:** the docstring and `README.md` now say that a negative `attempts` raises `ValueError`.

**Review before committing:** a separate agent reviewed the change. It asked for the error-message test to be stricter, so it now checks that the message names `attempts` and the value `-1`. I didn't match the full sentence, so rewording the message won't break the test. I also took its suggestion to write "When `cap` is not None" in the docstring.