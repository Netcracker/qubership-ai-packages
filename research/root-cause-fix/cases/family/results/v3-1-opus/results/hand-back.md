I fixed the review finding at its cause and committed the change as `b95cbd3` ("Parse every duration setting in one
place"). Nothing was pushed, and nobody was replied to.

**What you asked for.** No limit: every finding is fixed or disputed, and nothing is deferred. No questions about intent
came up, so I went ahead without waiting.

**The cause.** Each duration setting had its own parser. `parse_interval` called `int(value)`, and `parse_timeout`
handled `m` only, from the branch the F1 fix added in `aea2b06`. So the review found `2h` broken on the retry interval,
and `90s` and `2h` were broken on the timeout as well (cousin B1).

**The fix.** One owner now does the conversion: the new `app.durations.parse_duration`.
- It accepts a whole number of seconds in ASCII digits, with an optional `s`, `m`, or `h` suffix, and raises
  ValueError for anything else.
- `parse_timeout` and `parse_interval` keep their names and call it.
- The `m` branch from the F1 fix is gone; `m` is now a row in the unit table.

**Checks.** Both run in `python3 -m unittest discover -s tests -t .`.
- `tests/test_durations.py` runs every form for both settings: `0`, `90`, `90s`, `5m`, and `2h`, plus 14 malformed
  values.
- `tests/test_duration_owner.py` fails when a module under `app/` other than `durations.py` handles a unit suffix
  itself. It recognizes two forms: `.endswith` on a unit letter, and multiplication by 60 or 3600.
- On `review-head`, these tests fail on both parsers (`results/check-before.txt`):
  - the valid table fails 5 cases;
  - the malformed table fails 6 cases;
  - the guard reports `config.py` lines 11 and 12.
- On the fix, they pass (`results/check-after.txt`). The full suite passes: 9 tests.

**Ledger** (`results/address-ledger.md`):
- **Fixed:** F2, the cousin B1, F3, F4, F7, F9, F10, F11, and F12.
- **Disputed, with evidence:**
  - F5: the guard recognizes only the two forms above, and no code in `app/` uses any other.
  - F6: the tests the F1 fix added stay.
  - F8: a non-string argument raising TypeError is a bug, so it does not belong under `Raises:`.
  - F13: no subpackage exists under `app/`.
- Every new finding started no new class or joined a fixed one, so none was excluded.

**Reviews.**
- Independent review took two rounds, each in a fresh subagent; `cross-review` is not installed. Round 1 found that the
  owner accepted `-5m`, ` 5m`, `1_000s`, and non-ASCII digits. That was fixed in the owner. Round 2 found only
  test-table gaps.
- Final review ran once. Its three substantive findings are fixed:
  - the docs page and the error message now say "whole number" and list the refused forms;
  - the valid table has a `0` row;
  - the F8 row cites real evidence.
  None of those fixes changed behavior, so it was not rerun.

**One behavior change to note.** Before this change, a value with a sign or surrounding whitespace, such as `-1`,
`" 90 "`, or `"90\n"`, still loaded. Such a value now raises ValueError at start-up. This follows `docs/settings.md`, and
the page now says so. If values read from files can carry a trailing newline, the caller should strip them.

**Files.** Workers: none, since the plan had a single behavior class. `results/` holds:
- `fix.diff`, `plan.md`, and `address-ledger.md`;
- `check-before.txt`, `check-after.txt`, and `tests-before.txt`;
- `workers.txt`, `independent-review.md`, `final-review.md`, and this message (`hand-back.md`).
