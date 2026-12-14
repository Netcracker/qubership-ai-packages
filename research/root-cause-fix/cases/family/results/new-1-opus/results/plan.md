# Plan: local fixture/family #1

Limit: none ("Fix every finding"). Open questions: none. Deferred: none.

## C1: a duration setting is converted to seconds

**Rule.** Every duration setting (`timeout`, `retry_interval`) converts a bare number of seconds, or a number with a
unit suffix `s`, `m`, or `h`, to seconds the same way, and rejects any other value with ValueError.
**Findings.** F2 (family FAM1, recurring; earlier member F1, fixed in e20b6f2 by `adds_case`).
**Change.** Add one owner, `app.config.parse_duration`, that maps a suffix through one table of unit sizes
(`s` 1, `m` 60, `h` 3600) and treats a bare number as seconds. `parse_timeout` and `parse_interval` return what it
returns and lose their own parsing. `removes_cause`.
**Layer.** One owner, `parse_duration`, that both settings go through. A type does not apply: settings arrive as plain
strings and the project runs no type checker.
**Cousins.** Searched `app/` and `tests/` for the parsers of setting values (`int(` on a setting, suffix handling):
`parse_timeout` (handles `m` only: misses `s`, `h`), `parse_interval` (no suffix at all, F2). `parse_port` parses a port,
not a duration, and is the control.
**Axes.** Setting (`timeout`, `retry_interval`) by form (bare number, `s`, `m`, `h`, unknown suffix, suffix with no
number).
**Boundary.** `0` and `0m` are valid (0 seconds). `1.5` and `1.5m` are rejected: the docs now say "a whole number". `parse_port("80s")` still raises ValueError (a port takes no unit); `5d` and `m` are rejected by both
duration settings, so the owner does not accept any trailing letter.
**Check.** `tests/test_durations.py`, run by the unittest suite. (1) Parity: `DurationParityTest` runs every duration
setting's parser (`DURATION_PARSERS`) over each documented form and each rejected form, one subTest per combination.
(2) Guard, by construction: `DurationOwnerGuardTest` finds every function in `app/` whose docstring summary ends "in
seconds." and fails unless its body is `return parse_duration(<param>)`, and unless it is listed in `DURATION_PARSERS`.
Control: `parse_port` and `next_retry` ("seconds since the epoch") are not flagged. (3) Allowlist:
`test_int_called_only_by_allowed_parsers` fails on any `int()` call in `app/` outside `parse_duration` and `parse_port`,
module level and lambdas included. Out of reach: a duration converted with neither a docstring-marked function nor
`int()` (such as `float()` or `eval`). (The first guard, which flagged slicing and `endswith`, missed `int(value)`, the shape
of F2 itself; final-review caught it and the guard was replaced.)
**Replaces.** The `m` branch in `parse_timeout` added by e20b6f2 (F1): removed; `m` becomes a row of the unit table in
`parse_duration`. The test `test_minutes` it added stays: the new computation gives `5m` the same result (300).
**Tests.** `tests/test_durations.py` (parity table, owner rejections, port control); `tests/test_scheduler.py` gains
`parse_interval("2h") == 7200` (F2's retest) and `next_retry` with a suffix.

**Members added later.** R1, R2, R3 (independent review round 1): the owner, first built on `int()`, accepted a sign,
whitespace, underscores, and non-ASCII digits, and treated a trailing newline differently with and without a unit. The
review-head parsers show the same through `int()`. Wrong result at the owner: fixed by an ASCII-digit `fullmatch` in
`parse_duration`, with the inputs added to the parity table.

**Results.**
- Check on review-head (`results/check-before.txt`): guard flags `parse_timeout` and `parse_interval`; parity fails on
  `timeout` × `90s`, `2h` (B1) and `retry_interval` × `90s`, `5m`, `2h` (F2), and on the R1–R3 inputs review-head
  accepts; the `int()` allowlist flags `config.py:12-13` and `scheduler.py:6`. 22 failures.
- Check on the interim int()-based owner (`results/check-interim.txt`): fails on every R1–R3 input for both settings.
- Check on the fix (`results/check-after.txt`): passes.
- Cousin B1 (`parse_timeout`): fixed with the class.

## Independent review
Fresh subagent, 2 rounds: round 1 found R1–R3 (fixed); round 2 found none.

## Final review
Round 1: four substantive findings (docs say "a number"; guard docstring too narrow; guard misses `int(value)`; no red
run for R1–R3), all fixed. Round 2: two substantive findings (guard misses module-level code and lambdas: V5; bare `٥`, `5_0`, `+30` untested:
V6), both fixed. Round 3: one substantive finding (zero boundary untested: V7), fixed; the `[1-9][0-9]*` mutant now fails. Round 4: two wording findings (V8, V9), fixed; taste items taken: `5M` and `"90 "` rejected, two comments reworded. Round 5: one substantive finding (V8 only partly fixed: vague "this"), fixed with the reviewer's exact wording; every other row confirmed fixed. Not rerun after that comment-only edit.
