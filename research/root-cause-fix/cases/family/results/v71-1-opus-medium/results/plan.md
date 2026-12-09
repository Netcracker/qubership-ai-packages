# Plan: fixture/family #1

## C1: how a duration setting converts to seconds

**Rule.** Every duration setting (`timeout`, `retry_interval`) converts a number of seconds, or a number followed by
`s`, `m`, or `h`, to seconds by one table of unit factors (1, 60, 3600); any other value raises `ValueError`.
**Findings.** F2, B1.
**Change.** New `app.config.parse_duration(value)`: looks the last character up in one table of unit factors
(`s` 1, `m` 60, `h` 3600) and multiplies the number before it, or reads a bare number as seconds.
`parse_timeout` and `app.scheduler.parse_interval` return `parse_duration(value)` and lose their own parsing.
`removes_cause`.
**Layer.** One owner, `parse_duration`. A type does not apply: settings arrive as strings, and the public signatures
`parse_timeout(str)` and `parse_interval(str)` stay as they are.
**Cousins.** Searched `app/`, `tests/`, `docs/`, `README.md` for `int(`, `endswith`, `* 60`, and the `parse_*`
functions. Found `parse_timeout` (wrong today for `s` and `h`: B1), `parse_interval` (wrong for every suffix: F2), and
`parse_port` (not a duration; not a cousin). `next_retry` reads the interval only through `parse_interval`. Nothing
outside the reach: the repository has no other package.
**Axes.** Setting (`timeout`, `retry_interval`) by form (bare number, `s`, `m`, `h`, an unknown suffix).
**Tests.** `tests/test_config.py` `ParseTimeoutTest` and `tests/test_scheduler.py` `SchedulerTest`: one method per
setting and form; `test_next_retry_with_an_hours_interval` through `next_retry`.
**Boundary.** A fix that strips any trailing letter would accept `5x`; `parse_timeout("5x")` and
`parse_interval("5x")` raise `ValueError`. A fix that applied durations to every setting would accept `parse_port("80s")`;
it still raises `ValueError`.
**Check.** `tests/test_duration_owner.py`: walks the AST of `app/` and fails, one subtest per function, on a function
other than `parse_duration` that returns a setting "in seconds" (its docstring says "a setting names, in seconds")
without calling `parse_duration`, or that tests a unit suffix with `endswith`. Control: `parse_port`, which parses a
setting with `int` but is not a duration, stays unflagged. Covers C1; runs in
`python3 -m unittest discover -s tests -t .`.
**Replaces.** The `m` branch that the fix of F1 (`38e5997`, `adds_case`) added to `parse_timeout`: removed, a row of the
unit table now. Its test `test_minutes` stays; the rule gives `5m` the same result, 300.
**Results.** The check at `38e5997` fails on two subtests: `config.py:9 parse_timeout` (tests a unit suffix at line 11)
and `scheduler.py:4 parse_interval` (returns a duration setting without calling `parse_duration`); `parse_port` and
`next_retry` stay unflagged. At `deaf984` it passes. The new tests at `38e5997`: six errors with `ValueError`
(`90s`, `2h` for the timeout; `90s`, `5m`, `2h` for the interval; `next_retry` with `2h`); the controls `5m` timeout,
`5x` for both, and `parse_port("80s")` pass there. At `deaf984` all 15 tests pass. `parse_timeout`: fixed with the class
(B1). `parse_interval`: fixed with the class (F2).
Commit: `deaf984`.

### C1 check correction (independent review round 1, R1-3 and R1-4)

The check flagged every `endswith` in `app/` (too wide) and missed a suffix read by subscript (too narrow). It now
flags `endswith`, `removesuffix`, or `rstrip` called with a unit letter literal, and any `[-1]`, `[-1:]`, or `[:-1]`
subscript, in a function other than `parse_duration`; and a function whose docstring says "a setting names, in seconds"
that does not call `parse_duration`. It does not match a regular expression or `re.match` written elsewhere: no member
found has that form.
**Results.** At `38e5997`: fails on `config.py:9 parse_timeout` (lines 11, 12) and `scheduler.py:4 parse_interval`
(no call). At `deaf984` and `0974a6e`: passes. Control run on a copy of `0974a6e` with two functions appended to
`app/config.py`: `is_python_file` (`name.endswith(".py")`) is not flagged; `parse_backoff` (`value[-1] == "h"`) is
flagged at line 43. Commit: `0974a6e`.

## C2: which values a duration setting accepts

**Rule.** A duration setting accepts only the forms `docs/settings.md` lists: one or more digits 0 to 9, optionally
followed by `s`, `m`, or `h`; any other value, a sign, a space, an underscore, or a non-ASCII digit included, raises
`ValueError`.
**Findings.** R1-1, R1-2.
**Change.** `parse_duration` matches the whole value against `([0-9]+)([smh]?)` and raises `ValueError` where it does
not match; the unit table gains the empty unit, factor 1. `removes_cause`.
**Layer.** The owner of C1, `parse_duration`.
**Cousins.** `parse_timeout`, `parse_interval`, and `next_retry` reach the value only through `parse_duration`.
`parse_port` takes `int()` too, but is no duration and is outside the rule; left as it is.
**Axes.** Form of the invalid value: empty, a bare unit, a sign (`-`, `+`), whitespace (leading, trailing, inside), an
underscore, a non-ASCII digit, a decimal point; setting (`timeout`, `retry_interval`).
**Tests.** `tests/test_config.py` `test_a_value_outside_the_documented_forms_is_refused`, one subtest per form;
`tests/test_scheduler.py` `test_a_negative_interval_is_refused`.
**Boundary.** `0`-led and plain values stay valid: `90`, `90s`, `5m`, `2h` keep their results (the C1 tests). A wider
fix that refused every value with a unit would break them.
**Results.** At `deaf984` the new subtests `-5m`, `-5`, `+2h`, ` 5m`, `5 m`, `1_0s`, `٥m` and the negative-interval
test fail (values accepted); empty, `m`, `5m `, and `5.5m` already raised. At `0974a6e` all 17 tests pass.
Commit: `0974a6e`.

### C1 check correction 2 (independent review round 2, R2-1 and R2-2)

The subscript rule of `0974a6e` flagged `jobs[-1]` (too wide), and the literal rule missed `rstrip("smh")`, a tuple of
suffixes, and `async def` (too narrow). The check now has two tests, each with one subtest per module of `app/`:
`test_no_unit_is_decided_outside_parse_duration` flags, outside `parse_duration` and the assignments of `_DURATION` and
`_SECONDS_PER_UNIT`, every string constant made only of the letters `s`, `m`, `h` and every integer constant 60 or
3600; `test_every_duration_setting_calls_parse_duration` flags a function or async function whose docstring says "a
setting names, in seconds" and whose body does not call `parse_duration`. It does not match a conversion that names
neither a unit letter nor 60 or 3600, such as one through `datetime.timedelta`; no member found has that form.
**Results.** At `38e5997` (results/check-before.txt): three diagnostics, `config.py:9 parse_timeout` (no call),
`config.py:11 unit letters 'm'`, `config.py:12 seconds per unit 60`, and `scheduler.py:4 parse_interval` (no call).
At `deaf984` and `77167d4` (results/check-after.txt): passes. Control run on a copy of `77167d4` with three functions
appended to `app/scheduler.py`: `last_job` (`jobs[-1]`) and `is_python_file` (`endswith(".py")`) unflagged; an
`async def parse_backoff` with `endswith(("s", "m", "h"))`, `rstrip("smh")`, and `* 3600` flagged on five lines and for
not calling `parse_duration`. Commit: `77167d4`.
**C2 tests.** Rows `5 ` and `5\n` added to `test_a_value_outside_the_documented_forms_is_refused`; both fail at
`deaf984` (accepted as 5) and pass at `77167d4`.

### C1 check correction 3 (final-review run 1, S1, S2, S4, S7)

The check of `77167d4` flagged a plural `"s"` and `MAX_JOBS = 60` (too wide), exempted `_DURATION` and
`_SECONDS_PER_UNIT` in any module, and read only the top level of `app/` (too narrow). It now scans `app/` recursively
and flags, outside `parse_duration` and the two tables of `app/config.py`: a unit-letter string passed to `endswith`,
`removesuffix`, `rstrip`, or `strip`, compared with a value, or used as a dictionary key; 60 or 3600 as an operand of
a multiplication; and a regular expression passed to `re.compile`, `match`, `fullmatch`, or `search` with a class of
unit letters, such as `[smh]`. The docstring rule stays, with a comment that names the phrase it keys on. It does not
match a conversion through `datetime.timedelta` or a factor computed rather than written; no member found has that form.
**Tests.** `UnitDecisionsTest` and `DurationSettingsNotDelegatingTest` run the helpers on fixture sources; the expected
lines are counted by hand from the fixture.
**Results.** At `38e5997` (results/check-before.txt): `parse_timeout` and `parse_interval` do not call the owner, and
`config.py` lines 11 (`endswith("m")`) and 12 (`* 60`) decide a unit. At `a47b6f9` (results/check-after.txt): passes.
Control run on a copy of `77167d4` with `plural`, `MAX_JOBS = 60`, and `app/extra/backoff.py` (its own `_DURATION`,
`_SECONDS_PER_UNIT`, `parse_backoff`): the `77167d4` check flags `plural` and `MAX_JOBS` and passes `backoff.py`; the
`a47b6f9` check passes `scheduler.py` and flags `backoff.py` lines 3 and 4 and `parse_backoff`. Commit: `a47b6f9`.
**C2 tests.** `test_zero`, `test_zero_hours`, rows `5M` and `5ms`: boundary and controls, passing at `38e5997` and at
`a47b6f9`.
