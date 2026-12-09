I fixed both problems and committed the change on `main` as `523c8d5`. `python3 -m pytest -q` passes (7 tests).

- **Cap:** `delays` now limits every delay by `cap`, the first one included. `delays(10, 2, 3, cap=5)` returns `[5, 5, 5]`.
- **Negative attempts:** `delays(1, 2, -1)` now raises `ValueError("attempts must be 0 or more, got -1")`.
- **`cap=0` behavior change:** the old code skipped the cap when `cap` was falsy, so `cap=0` meant "no cap". It is now a real cap of zero, so `delays(1, 2, 3, cap=0)` returns `[0, 0, 0]` instead of `[1, 2, 4]`. I changed it because the README says no delay exceeds `cap`. The commit message records it.
- **Tests:** I added five tests for these cases: a cap below the base, a delay equal to the cap, `cap=0`, `attempts=0`, and a negative `attempts`.
- **Red run:** I ran the suite against the old `backoff.py`. The cap-below-base test and the zero-cap test failed with wrong values. The negative-attempts test failed with a `NameError`, because I had not yet added `import pytest` to the test file; that failure does not show the old code returning `[]`.
- **Final review:** a fresh-context review found nothing substantive. It suggested mentioning the `cap=0` change in the commit message, which I did. I did not update the README, since it doesn't mention exceptions and its cap claim is now true.