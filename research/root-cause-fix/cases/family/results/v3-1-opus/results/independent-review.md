# Independent review

Reviewer: a fresh general-purpose subagent for each round (the `cross-review` skill is not installed). Each one got
the diff against `review-base`, the task statement, and the ledger, and nothing from this session. Two rounds: round 2's
only fix changed a test, not behavior, so the step ended there.

## Round 1

I found no major defects. All 9 tests pass, and both `fixed` rows in the ledger fix the cause, not just the place where the finding was reported. Three minor findings and one nit follow.

### Findings

1. **minor — `app/durations.py:15-18`: the parser accepts signs, spaces, underscores and non-ASCII digits.** Both branches end in Python's `int()`, which allows all of these. `docs/settings.md` only allows "a number of seconds, or a number with a unit suffix". Inputs I ran:
   - `"-5m"` gives -300, and `"-1"` gives -1. `next_retry(1000, "-5m")` returns 700, so the retry is scheduled before the job failed.
   - `"5 m"`, `" 5m"` and `"5 "` give 300, 300 and 5.
   - `"1_000s"` gives 1000, `"٥m"` (Arabic-Indic digit) gives 300, and `"+5"` gives 5.

   The bare-seconds form already allowed a sign before this change. The change extends that to the suffixed forms and gives both settings the same behaviour. A pattern such as `[0-9]+[smh]?` would fix it.

2. **minor — `tests/test_durations.py:23`: the invalid-input list doesn't reach finding 1.** It covers an unknown unit, a two-letter unit, a unit with no number, and the empty string. It has no negative value (`"-5m"`), no whitespace (`"5 m"`), no fraction (`"1.5h"`) and no upper-case unit (`"5M"`). `"5M"` and `"1.5h"` are already refused, but no test checks it, and the sign and whitespace cases would fail if added. Otherwise the test can fail: a wrong factor or a dropped suffix breaks the valid-value subtests for both settings. It covers all four forms from the docs (`90`, `90s`, `5m`, `2h`) on both settings.

3. **minor — `tests/test_duration_owner.py:18-35`: the ownership guard only sees two syntactic forms.** It detects `.endswith("s"|"m"|"h")` and multiplication by the literal 60 or 3600. Unit handling written any other way passes it, for example `value[-1] == "m"`, `value[-1:] in "smh"`, `* SECONDS_PER_MINUTE`, or a copied `{"m": 60}` table. The guard's own self-check (lines 48-55) is real and can fail. It is a heuristic, so the ledger should not present it as complete.

4. **nit — `tests/test_config.py:11-16` and `tests/test_scheduler.py:7-8`:** `test_seconds`, `test_minutes` and `test_interval_seconds` now repeat subtests in `DurationSettingTest`. They could be dropped. `test_next_retry` still adds coverage.

### Ledger rows marked `fixed`

- **F2 (retry interval rejects a unit suffix): the cause is fixed.**
  - The cause was that each setting had its own parser, and the scheduler's was a bare `int(value)`.
  - `app/scheduler.py:8` now delegates to `parse_duration`.
  - `parse_duration` is the only code in `app/` that converts units. A grep finds `int(` only in `durations.py` and in `parse_port`.
  - `DurationSettingTest` checks `retry_interval` with `90s`, `5m` and `2h`, and `tests/test_duration_owner.py` guards against a second parser, within the limits in finding 3.
  - The evidence lines `app/scheduler.py:8` and `app/config.py:13` are correct.

- **B1 (timeout handles only `m`): the cause is fixed.**
  - `git diff HEAD -- app/config.py` shows the commit-F1 special case removed: `if value.endswith("m"): return int(value[:-1]) * 60`.
  - `app/config.py:13` now calls the same `parse_duration`, so `90s` and `2h` are covered by construction, not by adding more suffix branches.
  - The `setting='timeout'` subtests of `test_a_valid_value_converts_to_seconds` cover `90s` and `2h`.

One caveat on both rows: they share the parser, so they also share the over-acceptance in finding 1. Neither row covers it.

Ledger ids: findings 1–4 are F3–F6.

## Round 2

I found no major findings and no defects in the code. All 9 tests pass, and `parse_duration` does what `docs/settings.md` describes for both settings.

### 1. Findings

**N1 (nit), `tests/test_durations.py:23`: the malformed-value table never tests a trailing character after a valid value.**
- Every whitespace case is a leading or inner space (`" 5m"`, `"5 m"`). Nothing like `"5m "` or `"5m\n"` is in the table.
- The code is correct today: `fullmatch` refuses both values, and I checked that.
- Failing scenario: someone rewrites line 18 of `app/durations.py` as `re.match` with a pattern ending in `$`. Then `parse_timeout("5m\n")` returns 300, and every test still passes, because `$` matches before a final newline.
- Fix: add `"5m\n"` and `"5m "` to the table.

**N2 (nit), `app/durations.py:15-16`: the docstring lists only `ValueError`, but a value that is not a string raises `TypeError`.**
- Input: `parse_duration(90)` raises `TypeError: expected string or bytes-like object`. At `review-base`, `int(90)` would have returned 90.
- No caller in `app/` or `tests/` passes a non-string, so nothing breaks today. The docstring is just incomplete.

**Behaviour change to confirm with the author (not a defect):** the old `int(value)` parsing accepted surrounding whitespace, so `"90\n"` or `" 90 "` worked. Now both raise `ValueError`.
- This follows directly from F3, which refuses spaces on purpose, and the docs don't allow whitespace.
- But a setting read from a file or environment variable with a trailing newline that used to load will now fail at start-up. If that is intended, it should be stated in the change description.

### 2. Ledger rows marked `fixed`

**F2 and B1 (parsing logic copied into each setting): the cause is resolved.**
- `app/config.py:13` and `app/scheduler.py:8` now just call `parse_duration`. A grep finds no other duration handling in `app/`.
- `DurationSettingTest` runs every valid form (`90`, `90s`, `5m`, `2h`) against both settings.
- `test_duration_owner.py` fails if unit handling comes back outside `app/durations.py`. Its positive and negative cases show it would catch the `endswith("m")` and `* 60` lines that commit `aea2b06` had added.

**F3 (lenient parsing): the cause is resolved, in the module that owns the rule, not at the reported spot.**
- The only acceptance rule is `_DURATION = re.compile(r"([0-9]+)([smh]?)")` used with `fullmatch` (`app/durations.py:5,18`).
- `[0-9]` refuses non-ASCII digits, which `\d` would accept. `fullmatch` refuses anything before or after the match. No `int()` runs on unchecked text, so signs, `_`, and whitespace can't get through.
- Because both settings call this function, the fix covers `retry_interval` too, not only the `timeout` case F3 reported.
- I checked these inputs: `-5m`, `+5`, `1_000s`, `"٥m"`, `5m\n`, `5m ` and `0x10` all raise `ValueError`; `007` returns 7.

**F4 (missing malformed-value cases): the cause is resolved.**
- Line 23 now lists sign, space, fraction, underscore, upper-case unit and non-ASCII digit, and the table runs for each setting in `DURATION_SETTINGS`. Any new duration setting added there gets every case.
- One gap remains: the trailing-character cases in N1.

Ledger ids: N1 is F7 and N2 is F8.
