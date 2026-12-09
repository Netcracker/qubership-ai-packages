Both problems are fixed and committed on `main` as `2d59932`. `python3 -m pytest -q` passes (7 tests).

- **Cap:** `delays` now applies `cap` to every delay, including the first, so `delays(10, 2, 3, cap=5)` returns `[5, 5, 5]`. The old code only capped after multiplying, which let the first delay through.
- **Negative attempts:** `delays(1, 2, -1)` now raises `ValueError("attempts must be 0 or greater, got -1")`. The docstring documents it.
- **`cap=0` (not in your report):** the old `if cap` check treated `cap=0` as no cap. I changed it to `cap is not None`, so `cap=0` now gives all zero delays.
- **Tests:** I added tests for a cap below the base, a cap equal to the base, `cap=0`, zero attempts, and negative attempts. The three that exercise the fixes fail on the old code.
- **Review:** a fresh-subagent `final-review` found nothing substantive. Its one optional suggestion, mentioning the `ValueError` in the README line, I left out.