# Plan: fixture/family request 1

## C1: how a duration setting is converted to seconds

**Rule.** Every duration setting (`timeout`, `retry_interval`) is converted to seconds by one rule: a whole number of
seconds, or a whole number followed by `s` (x1), `m` (x60), or `h` (x3600); any other value raises `ValueError`.
**Findings.** F2, B1.
**Change.** Add `parse_duration(value)` to `app/config.py`, which reads the number and an optional suffix from one
table of unit factors. `parse_timeout` and `app.scheduler.parse_interval` return `parse_duration(value)` and lose
their own parsing. `removes_cause`. No place that is right today is edited, so there is no smaller fix to choose
between.
**Layer.** One owner, `app.config.parse_duration`. A type does not apply: the settings arrive as strings and the
public functions return `int` seconds, which their callers (`next_retry`) rely on.
**Cousins.** Searched `app/` and `tests/` for `int(`, `endswith`, `60`, `3600`, and every function that reads a setting:
`parse_port` (not a duration: stays as it is), `parse_timeout` (wrong today: B1), `parse_interval` (F2),
`next_retry` (goes through `parse_interval`). Nothing outside the reach: the repository has no other package.
**Axes.** Setting parser (`parse_timeout`, `parse_interval`, and `next_retry` through it) by form (bare number,
`s`, `m`, `h`) by validity (valid, unknown suffix `x`, suffix with no number, two-letter suffix `ms`, empty).
**Tests.** `tests/test_duration.py`: `DurationSettingTest` with one subtest per parser and per valid form, one per
parser and per invalid form, and `parse_port("8080s")`; `tests/test_scheduler.py`: `next_retry` with an `m` interval.
**Boundary.** `parse_port("8080s")` still raises `ValueError`: a fix that routed every numeric setting through the
duration parser would accept it. `parse_duration("5ms")` and `parse_duration("5x")` raise: a fix that stripped any
trailing letters would accept them.
**Check.** `tests/test_duration_parsing.py` (named `test_duration_owner.py` until `755478b`): walks the modules under `app/` with `ast` and fails, once per function, on
a function other than `parse_duration` that calls `.endswith` with a unit-suffix literal (`"s"`, `"m"`, `"h"`) or
multiplies by `60` or `3600`. It matches suffix tests and unit factors written in the source; a parser that has no
suffix handling at all, as `parse_interval` at the start, is out of its reach and is shown by the tests above.
Control: `parse_port`, which reads a number with `int`, stays unflagged. Covers C1; runs in
`python3 -m unittest discover -s tests -t .`.
**Replaces.** The `m` branch that the fix of review F1 (`67bee64`, `adds_case`) added to `parse_timeout`: removed;
`m` is now a row of the unit table in `parse_duration`. Its test `ParseTimeoutTest.test_minutes` stays, with the same
expected 300 the rule gives.
**Results.** The check on `67bee64` fails with `['config:parse_timeout']`; on `02062e5` it passes. `parse_port` stays
unflagged before and after. `parse_interval` is out of the check's reach (it had no suffix handling to match) and is
shown by `DurationSettingTest`, which at `67bee64` errors for `parse_timeout` on `90s`, `2h` and for
`parse_interval` on `90s`, `5m`, `2h`, as does `test_next_retry_reads_a_unit_suffix`; all pass at `02062e5`. The
invalid-form subtests and `parse_port("8080s")` pass on both. Cousins: `parse_timeout` (B1) and `parse_interval` (F2)
fixed with the class; `parse_port` not a member.

## C2: what a duration's number may be

**Rule.** The number of a duration setting, before its optional suffix, is a non-empty run of the ASCII digits `0`-`9`;
any other number (a sign, whitespace, `_`, a non-ASCII digit) raises `ValueError`.
**Findings.** R1, R3 (docstring proposal, taken under the user's "fix every finding").
**Change.** `parse_duration` matches the value against `[0-9]+` followed by an optional unit from the unit table with
`re.fullmatch` before converting; its docstring names what it refuses. `removes_cause`.
**Layer.** The owner of C1, `app.config.parse_duration`, which every duration setting goes through.
**Cousins.** `parse_timeout`, `parse_interval`, `next_retry`: all go through the owner. `parse_port` also uses `int()`
but is not a duration (outside the rule; not reported).
**Axes.** Parser (`parse_timeout`, `parse_interval`) by kind of malformed number (sign `-`/`+`, leading space, inner
space, `_`, non-ASCII digit) by suffix present or not.
**Tests.** `DurationSettingTest.test_an_undocumented_form_is_refused` gains `-5`, `-5m`, `+5m`, ` 5m`, `5 m`, `5_0m`,
`٥m`, one subtest each per parser.
**Boundary.** `0`, `0s`, and `007m` are still accepted (digits only): a fix that also refused zero or leading zeros
would go past what the rule and the docs state.
**Intent.** The docs say "a number"; reading it as a run of digits is this session's judgment under "fix every
finding", flagged in the hand-back.

## C3: what the owner check finds

**Rule.** The owner check flags every function under `app/`, subpackages included, other than `parse_duration`, that
tests a value for a unit suffix (by `endswith`, or by comparing an index or slice with a unit literal) or converts a
unit to seconds (a multiplication by 60 or 3600, or a `timedelta` built from `minutes` or `hours`).
**Findings.** R2 (proposal, taken).
**Change.** `tests/test_duration_owner.py`: `rglob`, plus the two forms. `removes_cause`.
**Layer.** The check itself.
**Tests.** Runs of the check on `67bee64` (flags `config:parse_timeout`), on the fix (passes), and on a scratch copy of
`app/` with a subpackage `extra/units.py` holding one function per new form: `value[-1] == "h"`, `value[-1:] in ("m",)`,
and `timedelta(minutes=n)`; each must be flagged.
**Boundary.** `parse_port` stays unflagged.

**Results (C2).** The extended `test_an_undocumented_form_is_refused` fails at `02062e5` on 14 subtests (seven forms by
two parsers) and passes at `c406540`; `test_zero_and_leading_zeros_are_whole_numbers` passes on both.
**Results (C3).** On a scratch copy of `app/` with `extra/units.py`, the check reports
`['extra/units:by_index', 'extra/units:by_slice', 'extra/units:by_timedelta']` and leaves `by_port` unflagged; on
`67bee64` it reports `['config:parse_timeout']`; on HEAD it passes.

**Results (round 2 proposals, `4af3820`).** C2: with `_DURATION.match` and a `$`-anchored pattern, `test_an_undocumented_form_is_refused`
fails on `5\n` for both parsers; with `fullmatch` it passes. C3: on the scratch subpackage the check reports
`by_index`, `by_slice`, `by_timedelta`, `by_async`, `extra/units:parse_duration`, and `<lambda>@12`, and leaves `by_port`
unflagged; on `67bee64` it reports `['config:parse_timeout']`; on HEAD it passes.

**Results (final-review fixes, `755478b`).** `test_each_form_of_duration_parsing_is_found_in_any_module` writes sample
modules and asserts the exact places flagged (twelve forms) and those left alone (`config:parse_duration`,
`_DURATION_UNITS`, `parse_port`, `parse_count`). Disabling `_is_unit_timedelta`, `_is_suffix_comparison`, or
`_is_unit_factor_assignment`, or walking with `glob` instead of `rglob`, fails it. On `67bee64` the check on `app/`
reports `['config:parse_timeout']`; on HEAD it passes.
