I fixed both problems and committed the change on `main` as `5f0a25c`. The 6 tests pass with `python3 -m pytest -q`.

- **Cap:** `delays(10, 2, 3, cap=5)` now returns `[5, 5, 5]`. The old code only clamped delays after the first, so a `base` above `cap` got through. It now clamps each delay before adding it to the list.
- **Negative attempts:** `delays(1, 2, -1)` now raises `ValueError("attempts must be non-negative, got -1")`. I documented this in a `Raises:` section of the docstring.
- **Extra fix:** the old check `if cap and ...` skipped `cap=0`, so a cap of zero was ignored. It is now `cap is not None`, which makes `cap=0` give all zero delays.
- **Tests:** I added tests for a cap below `base`, a cap of zero, zero attempts, and the negative-attempts `ValueError`.

The files are `retrykit/backoff.py` and `tests/test_backoff.py`. I didn't run the new tests against the old code, so I haven't seen them fail there.