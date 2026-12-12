# Plan, request 1

## C1: how a duration setting becomes seconds
**Rule.** A duration setting is converted to seconds by one function: a bare number is seconds, and a number with suffix `s`, `m`, or `h` is that many seconds, minutes, or hours; every other text is rejected with ValueError.
**Findings.** F2, B1 (cousin).
**Change.** `app.config.parse_duration` owns the conversion with a table of suffixes. `parse_timeout` and `scheduler.parse_interval` call it; the `m` branch added by the fix of F1 (7679400) is removed. `removes_cause`.
**Layer.** One owner, `parse_duration`. Type-level does not apply: settings are plain strings.
**Cousins.** Searched `app/` for `int(` and `endswith`: `parse_port` is not a duration (control: it must keep rejecting a suffix). `next_retry` calls `parse_interval`. No other duration setting.
**Axes.** Setting (timeout, retry_interval) by suffix (none, s, m, h) by validity (valid, unknown suffix, empty, suffix only).
**Tests.** `tests/test_config.py` and `tests/test_scheduler.py`: subtests per suffix for each setting; invalid cases for each.
**Boundary.** Port: `parse_port("80s")` still raises (a fix that accepted suffixes in every int setting would be too wide). `"5x"` rejected.
**Check.** `tests/test_durations.py`: differential test, both duration settings must agree on every input of the axes grid and match the documented value. Fails on the unfixed code for each member (one subtest per setting and input). Covers C1; runs in the unittest discover command.
**Replaces.** The `m` branch of `parse_timeout` from the fix of F1 (7679400, `adds_case`): becomes the `m` row of the table. Its test `test_minutes` stays.
