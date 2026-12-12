Both problems are fixed and committed on `main` as `d502c31`. `python3 -m pytest -q` passes (8 tests).

- **Cap on the first delay:** the first delay is now `min(base, cap)`, so `delays(10, 2, 3, cap=5)` returns `[5, 5, 5]`.
- **`cap=0`:** the old check treated `cap=0` as "no cap". It is now applied, so `delays(1, 2, 3, cap=0)` returns `[0, 0, 0]`. This changes behavior for any caller that passed 0 to mean "no cap", and the commit message says so.
- **Negative `attempts`:** `delays(1, 2, -1)` now raises `ValueError: attempts must not be negative, got -1`.
- **Docs:** I added a `Raises:` entry to the docstring and one sentence to the README about the `ValueError`.
- **Tests:** I added tests for a cap below `base`, a cap equal to `base`, `cap=0`, `attempts=0` and negative `attempts`. Four of the new tests fail on the old code. The other new tests and the two existing ones pass on both.
- **Review:** a fresh-subagent review of the diff found nothing substantive. I took its suggestion to reword the docstring's first-delay sentence. I left two minor test points as they were: the `-5` case repeats the `-1` partition, and the error test matches part of the message text.

A negative `cap` still produces negative delays. That was outside the reported problems, so I didn't change it.