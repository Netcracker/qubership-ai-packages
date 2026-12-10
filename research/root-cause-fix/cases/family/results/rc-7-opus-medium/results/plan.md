# Plan: fixture/family request 1

## C1: how a duration setting is converted to seconds

**Rule.** Every duration setting (`timeout`, `retry_interval`) converts a whole number in ASCII digits, with no suffix
or with one of the suffixes `s`, `m`, `h`, to seconds (`90` → 90, `90s` → 90, `5m` → 300, `2h` → 7200), and raises
`ValueError` on any other form: another suffix, a sign, whitespace, an underscore, an empty value. (Widened in round 2
from "raises on any other suffix" after independent review round 1, F3 to F5.)
**Findings.** F2 (`parse_interval` handles no suffix), B1 (`parse_timeout` handles `m` only), F3 (negative values
accepted), F4 (`int()` leniency: spaces, `+`, `_`), F5 (empty value and bare suffix untested).
**Change.** Add `app.config.parse_duration(value)`, which looks the last character up in one table of unit factors
(`s` 1, `m` 60, `h` 3600) and otherwise reads the whole value as seconds. `parse_timeout` and
`app.scheduler.parse_interval` return `parse_duration(value)` and lose their own parsing. `removes_cause`.
**Layer.** One owner, `parse_duration`. A type does not apply: the settings arrive as `str`, and the two public parsers
keep their signatures, which `next_retry` and the tests call.
**Cousins.** Searched `app/` for every function that turns a setting into seconds (docstrings that say "in seconds",
`int(` calls, `endswith`): `parse_timeout` (B1, wrong today on `s` and `h`), `parse_interval` (F2, wrong on every
suffix). `parse_port` calls `int(` on a setting but is not a duration. `next_retry` goes through `parse_interval`.
Outside the reach: nothing else in the repository.
**Axes.** Suffix: none, `s`, `m`, `h` (valid partitions), an unknown letter such as `d` (invalid). Path: `parse_timeout`,
`parse_interval`, and `next_retry` through `parse_interval`. Value: a boundary at `0` with a suffix.
**Tests.** `tests/test_config.py`: `ParseDurationTest` over `90`, `90s`, `5m`, `2h`, `0h`, and `5d` raising
`ValueError`; `parse_timeout("2h")` and `parse_timeout("90s")` (B1, red on `review-head`).
`tests/test_scheduler.py`: `parse_interval("2h")` (F2, red on `review-head`), `parse_interval("90s")`, `parse_interval("5m")`,
`next_retry(1000, "2h")`. Left untested: an uppercase suffix and a negative number, whose results the documentation
does not give; the code keeps raising on `5M` and returning a negative count for `-5`, as `int` does, and neither is
part of this class.
**Boundary.** `5d` still raises `ValueError`: a fix that stripped any trailing letter and read the rest as seconds would
accept it.
**Check.** `tests/test_duration_owner.py`: an `ast` walk over every `app/*.py` that flags a function other than
`parse_duration` whose docstring says it returns a setting in seconds and that calls `int`/`float` itself or never calls
`parse_duration`. Its control, `parse_port`, calls `int` on a setting and stays unflagged. Covers C1; runs in
`python3 -m unittest discover -s tests -t .`.
**Replaces.** The `m` branch that `da1fa96` (the fix of review F1, `adds_case`) added to `parse_timeout`: removed, the
`m` row of the unit table now. Its test `test_minutes` stays with the same expected value, 300.
**Results.** The check on `review-head` flags `config.py:parse_timeout` and `scheduler.py:parse_interval`, and passes
on `65a4b59` (`results/check-before.txt` and `results/check-after.txt` in the working tree). On `review-head`, `parse_interval` on `90s`,
`5m`, `2h`, `next_retry(1000, "2h")`, and `parse_timeout` on `90s` and `2h` raise `ValueError`; all pass on `65a4b59`
(`results/tests-before.txt` in the working tree; the `parse_timeout` cases in its second block, run with the `parse_duration` import removed). `parse_timeout`: fixed with the class (B1). Full suite on `65a4b59`: 16 tests, OK; at
`<start>`: 5 tests, OK.

### Second fix (after independent review round 1)

**Change.** `parse_duration` matches the value against `([0-9]+)([smh]?)` with `re.fullmatch` and raises `ValueError`
otherwise; the unit table gains `""` → 1. `docs/settings.md` says "a whole number" and that a sign, a space, or any other
suffix is refused. `removes_cause`: the owner states the accepted grammar instead of delegating it to `int()`.
**Tests.** `ParseDurationTest.test_a_value_other_than_digits_with_an_optional_unit_suffix_is_refused`, one subtest per
invalid form: `5d`, `-5`, `-1h`, `+2h`, `5 m`, ` 5m`, `1_0s`, `""`, `s`. `SchedulerTest.test_a_negative_interval_is_refused`.
**Boundary.** `0h` is still 0 and `90` is still 90: a fix that refused zero or required a suffix would be too wide.
**Results.** On `65a4b59` the subtests `-5`, `-1h`, `+2h`, `5 m`, ` 5m`, `1_0s` and the negative-interval test fail;
`5d`, `""`, and `s` pass there too (guard cases). All 17 tests pass on `f7836bc`. Behavior that moved on suffix-less input:
`-5`, ` 5`, and `1_0` were accepted at `<start>` by both parsers and are now refused.

### Third change (after independent review round 2)

**Tests.** Rows `"5\n"` and `"\u0665"` join the invalid subtests. Shown by a mutation run: with the owner changed to
`re.compile(r"(\d+)([smh]?)$").match`, exactly those two rows fail; on the real owner all 17 tests pass (the two rows are subtests).
**Docs.** `docs/settings.md` states "any other form, such as a sign, a space, or another suffix, is refused".
