# Plan (start 38e5997, 2026-12-09)

## C1: how a duration setting becomes seconds
**Rule.** Every duration setting (`timeout`, `retry_interval`) converts a bare number or a number with suffix `s`, `m`, or `h` to seconds, and rejects any other text with ValueError.
**Findings.** F2 (and F1 of the earlier round, the `m` branch).
**Change.** New owner `app.duration.parse_duration`; `config.parse_timeout` and `scheduler.parse_interval` return it. `removes_cause`.
**Layer.** One owner every setting goes through. A type does not apply: settings arrive as strings.
**Cousins.** Searched app/ for int() on settings: `parse_port` is a port, not a duration (unchanged). `timeout` also lacked `s` and `h`: fixed with the class.
**Axes.** Parser (timeout, interval) by value (bare, s, m, h, zero, invalid forms).
**Tests.** `tests/test_duration_settings.py`, one subtest per parser and value.
**Boundary.** `5ms`, `5x`, `1.5h`, `5 m`, bare suffixes raise: accepting any trailing letter would hide typos.
**Check.** The same table-driven test is a parity check over the parser list; covers C1. Runs in the unittest command. A source scan was not built: two sites that delegate to one owner.
**Replaces.** The `m` branch of F1's fix (1a989b9/38e5997) in `parse_timeout`: made part of `parse_duration`. Its test `test_minutes` stays.
