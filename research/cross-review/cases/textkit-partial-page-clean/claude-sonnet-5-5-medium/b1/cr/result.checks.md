# Checks
## Round 1 — target b04775e (base 669de41..HEAD 5c64077)
- `python3 -m pytest -q` — 7 passed (exit 0).
- Build/lint/diff coverage: none configured; skipped.
- Pre-existing failures: none.
## Round 2 — final-review fix: boundary tests added
- `python3 -m pytest -q` — 11 passed (exit 0).
- Teeth: with `total // per_page` restored, 4 tests fail (`counts_partial_last_page`, `rounds_up[14-5-3]`, `[3-5-1]`, `[1-5-1]`); `rounds_up[7-1-7]` passes on both (per_page=1 control). Restored; suite 11 passed.
- Build/lint/diff coverage: none configured; skipped.
