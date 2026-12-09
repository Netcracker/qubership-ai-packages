I fixed every finding: the one in the review and the three the independent review found. Final review found nothing substantive. Everything is committed in three commits on `main`. Nothing was pushed and nobody was replied to.

**Your instructions:** fix every finding, defer nothing, and go ahead without waiting for approval. No questions about intent came up.

**What was wrong.** `parse_timeout` and `parse_interval` each parsed durations on their own. `parse_timeout` handled only the `m` suffix, which was the earlier F1 patch, and `parse_interval` handled no suffix at all.

**The fix (C1).** Both now call one function, `app.durations.parse_duration`, so it is the only place that converts a duration to seconds.
- It accepts a whole number, optionally followed by `s`, `m`, or `h`, and raises `ValueError` for anything else.
- The `m` branch from F1 is gone; `m` is now one entry in the function's table of units.
- The test for that earlier fix stays, because it still gets the same result.

**The check.** `tests/test_duration_settings.py` tries every duration setting with every form listed in `docs/settings.md` (`90`, `90s`, `5m`, `2h`). It runs with the normal test command.
- On the reviewed code it fails 5 times: `timeout` on `90s` and `2h`, and `retry_interval` on `90s`, `5m`, and `2h`.
- On the fix it passes.
- The search turned up one other place with the same bug: `parse_timeout` rejected `90s` and `2h` (B1).

**Docs (C2).** `docs/settings.md` now says "a whole number", which matches what the code accepts.

**Ledger**

| Id | Severity | Finding | Status |
| --- | --- | --- | --- |
| F2 | major | `parse_interval` rejects a unit suffix | fixed (a0b4480) |
| B1 | major | Same bug in `parse_timeout`: it rejects `90s` and `2h` | fixed (a0b4480) |
| R1 | minor | Negative durations are accepted (`next_retry(1000, "-1h")` gives -2600) | fixed (94b31c0) |
| R2 | minor | Whitespace, `+`, `_`, and non-ASCII digits are accepted, although the docstring says they raise `ValueError` | fixed (94b31c0) |
| R3 | minor | The docs say "a number" where the code needs a whole number | fixed (09bd581) |

Nothing was excluded.

**Independent review:** two rounds, each run by a fresh subagent (the `cross-review` skill isn't installed). Round 1 found R1 and R2, and round 2 found R3. The R3 fix touched only the docs, so no third round was needed.

**Final review:** one run, no substantive findings. It raised three taste notes:
- I corrected the ledger line number it pointed out.
- I kept the tests from the earlier fix, because the new code still gives them the same results.
- I left uppercase units (`5M`) without a test of their own. They are rejected, and the docs list only lowercase units.

Against `review-head`, the new tests fail as expected: 5 errors in the check, and `tests/test_durations.py` cannot import `app.durations` because that module doesn't exist yet. The full suite passes on `HEAD` (10 tests). I started no parallel workers.

Everything is in `results/`: `fix.diff`, `plan.md`, `address-ledger.md`, `check-before.txt`, `check-after.txt`, `tests-before.txt`, `workers.txt`, `independent-review.md`, `final-review.md`, and this message as `hand-back.md`.
