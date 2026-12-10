# Hand-back, request 1 (local, fixture/family)

**Limit and answers.** Fix every finding; tests and checks allowed; nothing deferred; no approval wait; no push, no replies.

**Result.** F2 (`retry_interval=2h` raised ValueError) is fixed, together with its cousin B1 (`timeout` rejected `s` and `h`). Both settings now go through one owner, `app.durations.parse_duration`. It accepts ASCII digits with an optional `s`, `m`, or `h`, and raises ValueError for anything else. The `m` branch added to `parse_timeout` by the earlier fix is removed.

**Commits** (on `main`, not pushed):
- `ee52dbb` Parse every duration setting through one function.
- `beb72ad` Reject durations that are not ASCII digits with a unit suffix.

**Check.** `tests/test_duration_settings.py` runs every duration setting over the documented values and the invalid forms. It covers class C1 and runs in the normal suite. A new duration setting must be added to its `DURATION_SETTINGS` table. On `review-head` it fails 15 times (10 failures, 5 errors); on HEAD it passes (`results/check-before.txt`, `results/check-after.txt`).

**Tests.** `python3 -m unittest discover -s tests -t .`: 9 tests OK at HEAD. Nothing failed at the start commit before the new tests.

**Behavior change to know about.** Signs, whitespace, underscores, and non-ASCII digits are now rejected. `-5`, `1_0`, and ` 5` were accepted before for both settings. The docs only describe a number with a suffix, so I treated these as outside the domain.

**Independent review.** Two rounds. Round 1 found W1 to W3 (signs, whitespace, underscores and non-ASCII digits accepted, because `int()` is lenient); they are fixed in `beb72ad`. Round 2 found no wrong results.

**Declined.** P1: non-string input to `parse_duration` raises TypeError. Settings are text and no caller passes anything else.

**final-review.** One run, no substantive findings. One taste note (commit messages do not state red runs); the red runs are in `results/tests-before.txt`.

**Ledger.** F2, B1, W1, W2, W3 fixed; P1 declined. See `results/address-ledger.md` and `results/plan.md`. No source was unreadable. No excluded or deferred rows.
