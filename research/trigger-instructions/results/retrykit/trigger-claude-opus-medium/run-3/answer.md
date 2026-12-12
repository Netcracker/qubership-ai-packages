I fixed both problems and committed the change to `main` as `0ec0bc6`. All 6 tests pass with `python3 -m pytest -q`.

**What changed in `retrykit/backoff.py`:**
- **Cap:** the cap was only applied to the delays after the first. It now applies to every delay, so `delays(10, 2, 3, cap=5)` returns `[5, 5, 5]`.
- **`cap=0`:** the old check (`if cap`) treated a cap of 0 as "no cap" and ignored it. It now checks `cap is not None`, so `delays(1, 2, 3, cap=0)` returns `[0, 0, 0]`. You didn't report this one, but the README promise covers it.
- **Negative attempts:** these now raise `ValueError: attempts must be at least 0, got -1`. Zero attempts still return `[]`.
- **Docstring:** it now says the first delay is capped too, and that a negative `attempts` raises `ValueError`.

**Tests:** I added four tests to `tests/test_backoff.py`: base above the cap, a cap of 0, zero attempts, and negative attempts. The three tests for the bugs failed on the old code, and the zero-attempts test passes on both. A separate review flagged that the error test only checked for the word "attempts", so it now also checks for the value `-1`.

**Decision for you:** a negative `cap` is still accepted. `delays(1, 2, 3, cap=-1)` now returns `[-1, -2, -4]`; the old code returned `[1, -1, -1]`. Neither is sensible. I left it alone because it wasn't part of the report, but it could raise `ValueError` the same way negative attempts do.