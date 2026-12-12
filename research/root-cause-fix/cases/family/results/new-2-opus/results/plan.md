# Plan: local fixture/family #1

Limit: none ("Fix every finding"). Nothing deferred. Open questions about intent: none.

## C1: a duration setting is converted to seconds

**Rule.** Every duration setting (`timeout`, `retry_interval`) converts a number of seconds, or a number with one of the
suffixes `s`, `m`, `h`, to seconds the same way, through one function; any other suffix is rejected.
**Findings.** F2 (and F1 of the earlier round, whose fix 48c2ca3 this replaces).
**Change.** New `app/durations.py` with `parse_duration(value)`: one table of units (`s` 1, `m` 60, `h` 3600), splits
off a trailing unit, `int()` of the rest times the factor. `config.parse_timeout` and `scheduler.parse_interval` return
`parse_duration(value)` and lose their own parsing. `removes_cause`.
**Layer.** One owner, `app.durations.parse_duration` (layer 2). A type does not apply: settings arrive as plain strings
and the project runs no type checker. Public signatures of `parse_timeout` and `parse_interval` are kept.
**Cousins.** Family sites `app.config.parse_timeout`, `app.scheduler.parse_interval` (from review.json). Searched the
rest of `app/` and `tests/` for `int(`, `endswith`, `* 60`, `3600`: only `parse_port` (`int(value)`), which is not a
duration and is the control. No other cousin.
**Axes.** Setting (timeout, retry_interval) × unit (none, s, m, h) × validity (valid number; bad suffix `x`, `ms`;
suffix with no number `h`; empty).
**Tests.** `tests/test_durations.py`: table-driven over every setting parser × every documented example (`90`, `90s`,
`5m`, `2h`) as subtests, plus rejected inputs (`5x`, `5ms`, `h`, `""`) for each parser. `test_scheduler`: `next_retry`
with `2h` (F2's retest, `parse_interval("2h") == 7200`).
**Boundary.** `parse_port("80s")` still raises (a non-duration setting does not take a suffix); `5x` and `5ms` raise.
**Check.** By construction plus guard: `tests/test_duration_guard.py`, an AST scan of `app/` that flags, outside
`app/durations.py`, any `.endswith(...)` call and any multiplication by the literals 60 or 3600 (a unit conversion done
around the owner). Control: `parse_port`'s `int()` and the owner itself stay unflagged. Members within reach: the
`m` branch of `parse_timeout`. Out of reach: `parse_interval` (a bare `int()` is indistinguishable from `parse_port`);
it is covered by the parity table in `tests/test_durations.py`, which also runs on the unfixed code and fails per
parser and example. Covers C1; runs in the unittest suite.
**Replaces.** The `endswith("m")` branch of `parse_timeout` added by 48c2ca3 (F1's fix, `adds_case`): removed; `m`
becomes a row of the unit table. Its test `test_minutes` stays (same result).

Waves: one class, no workers.

### Update after independent review round 1
- R1 joins C1 (same property, at the owner): the owner accepted signs, spaces, digit separators, non-ASCII digits
  because it delegated the number to `int()`. Owner now matches `[0-9]+[smh]?` with `re.fullmatch` and raises a
  ValueError naming the expected form. Tests: those inputs added to `REJECTED` for both parsers.
- R2: the guard missed a reimplementation via `v[-1:] == "h"` and a named factor. Check corrected: it also flags the
  unit names `s`/`m`/`h` as string literals and a slice or index of the last character outside the owner. The reviewer's
  example is now flagged on both lines; `parse_port` (control) stays unflagged.

### Update after independent review round 2
- R2 corrected again: the guard flags any string made only of unit names (`"smh"`) and the constants 60 and 3600
  anywhere (so a named factor), not only in a multiplication. Out of reach: a regular expression, a computed index
  (`v[len(v)-1]` without a unit literal); the parity and rejection tables cover the parsers' results.

### Update after independent review round 3
- R2 evidence narrowed, and the guard also flags 60.0 and 3600.0. R3 (int input) disputed, see ledger.

### After independent review round 4 (no accepted finding) and final review
- S1: rejection table is now bad number (empty, sign, space, separator, non-ASCII digit, fraction) × unit (none, s, m, h),
  plus each accepted value with a trailing newline, plus other suffixes. S2: positive and control cases for the guard.
  S3: zero accepted and pinned. T1, T2: test comments.

## Results
Check (`tests.test_duration_guard`, `tests.test_durations`, run by the unittest suite) on review-head: guard flags
`app/config.py:11` (endswith, unit name 'm'), `:12` (slice, factor 60); parity table fails timeout `90s`, `2h`,
retry_interval `90s`, `5m`, `2h`; rejected table fails, per setting, each bad number that `int()` accepted (sign, space, separator,
non-ASCII digit) and the newline cases; 29 failing cases in all (results/check-before.txt). On the fix: passes. Cousins: `parse_timeout` fixed with the class (B1); `parse_interval` is F2, outside the
guard's reach (bare `int()`), covered by the parity table. See results/check-before.txt, results/check-after.txt.
