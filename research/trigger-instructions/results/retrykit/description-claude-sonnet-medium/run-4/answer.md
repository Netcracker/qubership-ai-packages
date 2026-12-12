I fixed both problems and committed the change on `main` as `4bbac24`. `python3 -m pytest -q` passes (6 tests).

- **Cap:** the old code applied `cap` only after multiplying, so the first delay (`base`) was never capped. It also skipped the cap when `cap` was 0, because it tested `if cap`. Every delay, the first included, is now limited by `cap` whenever `cap` is not `None`. `delays(10, 2, 3, cap=5)` returns `[5, 5, 5]`.
- **Negative attempts:** `delays(1, 2, -1)` now raises `ValueError("attempts must not be negative, got -1")`. The docstring documents this under `Raises:`.
- **Tests:** I added tests for a cap below `base`, a cap of 0, zero attempts (still `[]`), and negative attempts raising `ValueError`.

Both changes alter behavior callers can see. A cap of 0 now yields zeros rather than being ignored, and a negative `attempts` raises instead of returning `[]`. I put both in the commit message.

My first `sed` command to add `import pytest` failed on macOS, so I added the import with Edit. That left the tests briefly failing before the final run, but the commit contains the fixed files.