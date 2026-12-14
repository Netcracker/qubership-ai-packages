## C1: how a duration setting becomes seconds

**Rule.** Every duration setting (`timeout`, `retry_interval`) is converted to seconds by one parser that accepts a bare
number of seconds or a number with `s`, `m`, or `h`, and rejects any other suffix.
**Findings.** F2 (and F1 of the earlier round, same family FAM1).
**Change.** `app.config.parse_duration` is the one owner, with a table of unit multipliers. `parse_timeout` and
`scheduler.parse_interval` call it. `removes_cause`.
**Layer.** One owner of the computation that both settings go through; a type does not apply (settings are strings).
**Cousins.** Searched `app/`: `parse_timeout` accepted only `m` (no `s`, no `h`): wrong today, fixed with the class.
`parse_port` is not a duration.
**Axes.** Setting (timeout, retry_interval) by input (`90`, `90s`, `5m`, `2h`, `5x`, ``, `m`).
**Tests.** `tests/test_durations.py`: one subtest per setting and input, with both parsers in one table.
**Boundary.** `5x` and `m` still raise ValueError: a fix that accepted any trailing letter would hide typos.
**Check.** Parity test in `tests/test_durations.py` over both parsers and the axes; runs in the unittest discover command.
Covers C1. Not a tooling change.
**Replaces.** The `m` branch of `parse_timeout` (F1's fix, `adds_case`): becomes the `m` row of the unit table. Its test
`test_minutes` stays.
