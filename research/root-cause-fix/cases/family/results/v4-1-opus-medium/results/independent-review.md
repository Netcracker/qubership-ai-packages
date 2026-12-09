# Independent review

## Round 1 (commits `02eabaa..7b14dd1`)

The reviewer's findings, as given:

1. Minor, `app/config.py:23-24`: `parse_duration` passes the number part to `int()` unchecked, so values outside the C1
   rule are accepted instead of raising `ValueError`. Run against HEAD: `"-5m"` → `-300`, `"5 m"` → `300`, `" 5s"` → `5`,
   `"1_0s"` → `10`, `"+2h"` → `7200`, `"٥m"` (Arabic-Indic digit) → `300`. The worst case is a negative
   `retry_interval`: `next_retry` (`app/scheduler.py:13`) then schedules the retry before the failure time. Bare numbers
   already behaved this way before the change (`int("-5")`), so this is old leniency now extended to suffixed values,
   not a new regression. The invalid controls in `ParseDurationTest` (`5x`, `5M`, `m`, empty string) cover none of
   these inputs. Fix: a `\d+` check on the number part, plus those inputs as controls.

F2 and B1: the rule holds on every path in reach; both settings return `parse_duration(value)`, and `next_retry` goes
through `parse_interval`. With 02eabaa's `app/` the check gives exactly the 5 recorded failures; at HEAD all 9 tests
pass. Limit of the check: it relies on the hand-written `PARSERS` dict, kept in step with the docs by
`test_every_documented_setting_has_a_parser`.

Places outside `parse_duration` that decide the property: none.

## Round 2 (commits `7b14dd1..f1d08fd`)

The reviewer's findings, as given:

1. Wrong count in the ledger (B2 Evidence and the C2 record's Results): both say "25 failures before the fix". Against
   7b14dd1's `app/config.py` the run gives `FAILED (failures=24)`: the six new invalid inputs (`-5`, `+5`, ` 5`, `5 `,
   `1_0`, `٥`) times the four suffixes (none, s, m, h). The four older inputs (`5x`, `5M`, `m`, `""`) already raised
   before the fix. Change both entries to 24.
2. C1 still works: `90`, `90s`, `5m`, `2h` return 90, 90, 300, 7200; `0` and `05m` parse; the full suite passes.
3. Edge cases outside the tests hold up (`app/config.py:23-26`): `"5\n"` and `"5s\n"` are rejected, `[0-9]` is ASCII
   only (`٥`, `5²` rejected), `(.?)` passes one character that the unit table then rejects (`5S`, `5٥`).
4. Untested cases: a space or newline after a suffix (`"5s "`, `"5s\n"`), rejected correctly today; no negative test
   through `parse_interval` or `next_retry` (taste, since the delegation is structural); no upper bound on very large
   values, outside C2.

B2: the C2 rule holds on every path; `parse_timeout` and `parse_interval` only return `parse_duration(value)`. With
7b14dd1's `app/config.py`, `test_rejects_other_values` fails on all 24 new subtests; at HEAD it passes.

Other places that decide the property: none. `parse_port` (`app/config.py:9-11`) still accepts `" 80"`, `"+80"`,
`"8_0"`, `"-1"`; it is not a duration setting, so C2 does not cover it; a separate class if the team wants it.

Disposition: finding 1 corrected in the ledger and plan (not a code change, so no new round). Items 2 to 4 ask for no
change. The `parse_port` note is outside the request (the function is from the base commit and the task statement does
not cover it); named in the hand-back.

## Round 3 (commits `f1d08fd..50735ff`)

The reviewer's findings, as given:

1. S1 (substantive), `tests/test_settings_doc.py:22`, `INVALID_VALUES`: the list is not crossed with the suffixes the
   way `test_config.py:30-32` is. Its bad-number forms come with one fixed suffix each: `-5m`, `+5`, `5 m`, ` 5s`,
   `1_0s`, `٥m`. Nothing ends in `h`, and the bare negative `-5` that B2 named is not in it. The commit message says a
   parser that goes around `parse_duration` "fails it whether it gets a unit wrong or accepts too much"; that does not
   hold. A mutant `parse_interval` that handles `h` itself with `int(value[:-1]) * 3600` and sends everything else to
   `parse_duration` passed the full suite and returned `parse_interval("-5h") == -18000`, and accepted `" 5h"` and
   `"1_0h"`. Fix: build `INVALID_VALUES` by crossing the six number forms with `["", "s", "m", "h"]`; ideally both
   tests share one list.
2. Taste, `tests/test_settings_doc.py:21` and `:73`: the comment and the name
   `test_every_parser_rejects_values_outside_the_docs` hang the rule on the docs, but `docs/settings.md` only says "a
   number", which does not exclude `-5m`. The ASCII-digits rule comes from C2.
3. Taste: `"5s\n"` and `"5mm"` are in the `parse_duration` test but not in `INVALID_VALUES`; harmless today.

Nothing else broke. T1 and T2 verified. B3: with `app/` at `7b14dd1`, 12 failures in the new test as recorded; at
`02eabaa`, 10 failures as recorded. B4: confirmed as boundary guards. Other places deciding the property: none.

Disposition: all three fixed in `67e2da0` (ledger B5, T3, T4).

## Round 4 (commits `50735ff..67e2da0`)

The reviewer's findings, as given:

1. Substantive, `tests/invalid_durations.py:5,11`: `_MALFORMED` is not crossed with each unit. Only the bad numbers are
   combined with `""`, `s`, `m`, `h`. The malformed forms each appear with one unit only: `5M`, `5s `, `5s\n`, `5ms`,
   `5mm`. A parser that skips the owner for `h` alone and accepts `5H` or `5h ` passes the whole suite.
2. Substantive, `tests/invalid_durations.py:8`: `_BAD_NUMBERS` has no decimal or exponent. A `parse_interval` that
   handles `h` itself with `re.fullmatch(r"[0-9.]+h")` and `float()` passes the suite; it accepts `1.5h` as 5400.0
   and returns 7200.0 for `2h`, which `assertEqual` treats as equal to 7200.
3. Nothing else wrong in the commit: rename (T3) correct; the shared list loses no case; imports work.

B5 mutant table (both settings identical): `h` via `int` passes at 50735ff, 6 fail at 67e2da0; `m`, `s`, bare via
`int` and `h`/bare via `float()` all fail at 67e2da0; `h` via `str.isdigit` + `int` 1 fails; `h` with ASCII digits
accepting `H`, `h` after `rstrip()`, and `h` via `[0-9.]+` + `float` still pass. Fix: cross `5H`, `5S`, `5h `, `5h\n`,
`5hh` with each unit, and add `1.5` and `1e3` to `_BAD_NUMBERS`.

Places deciding the property outside `parse_duration`: none in app code; the tests' `SECONDS_PER_UNIT` and `\d+`
reading of the docs are the oracle, not a second owner. Out of scope: `parse_port` (`app/config.py:11`) uses bare
`int()`.

Disposition: findings 1 and 2 fixed in the next commit (ledger B6).

## Round 5 (commits `67e2da0..HEAD`)

The reviewer's findings, as given:

1. Nothing broken; the commit changes only `tests/invalid_durations.py`, and its comments match the list.
2. Minor gap, `tests/invalid_durations.py:7` with `:11`: the newline case is crossed with each unit (`5s\n`, `5m\n`,
   `5h\n`) but never with no suffix. `5 ` is covered, `5\n` is not. Add `"5\n"` or `"\n"` to `_BAD_NUMBERS`.
3. B6 verified on both settings: `h` after `rstrip()` (2 failures), `[0-9]+[hH]` (1), `[0-9.]+h` with `float` (1),
   `[0-9]+h+` (1), `re.match(r"([0-9]+)h$")` (1), bare via `strip().isdigit()` (2). Still passing: bare number via
   `re.match(r"[0-9]+$")` (accepts `"5\n"`; a hypothetical mutant, not a wrong result a user hits, current code rejects
   it), and an `h` that rejects `0h` (`0` and `05m` are tested only on `parse_duration`, `tests/test_config.py:22`; the
   per-setting check sends one value per unit; hypothetical, cheap to send `test_each_unit` cases through each
   setting).
4. Places deciding the property outside `parse_duration`: none; the tests' unit table is the oracle.

Disposition: both gaps fixed in the next commit (ledger B7, B8). The skill stops before a sixth round, so that commit
was reviewed by final-review run 2, not by another independent round.
