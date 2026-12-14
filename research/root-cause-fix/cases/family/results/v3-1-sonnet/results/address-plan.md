# Plan

Limit: none (fix every finding). Nothing deferred. Intent questions: none open.

## C1: duration settings to seconds
**Rule.** Every duration setting (`timeout`, `retry_interval`) is converted to seconds by one computation that accepts a bare number or a number with suffix `s`, `m`, `h`, and rejects anything else.
**Findings.** F2 (and cousin B1: `parse_timeout` also rejects `s` and `h`; family FAM1 is recurring, F1's fix was `adds_case`).
**Change.** New owner `app.durations.parse_duration` with a table of suffix factors; `parse_timeout` and `parse_interval` delegate to it. `removes_cause`.
**Layer.** One owner every site goes through (layer 2). A type does not apply: settings arrive as strings.
**Cousins.** Searched `app/` for duration parsing: `parse_timeout` (reported by F1, still wrong for `s`, `h`), `parse_interval` (F2). `parse_port` is not a duration (control).
**Axes.** Setting parser (timeout, interval) x suffix (none, s, m, h) x invalid input (unknown suffix, suffix only, empty).
**Tests.** `tests/test_duration_settings.py` (the check, one subtest per parser x input), `tests/test_durations.py` (owner).
**Boundary.** `5x` and `m` still raise ValueError: a wider fix that tolerated unknown suffixes would accept typos. `parse_port("8080")` stays a plain int.
**Check.** Differential/parity test over both parsers and all suffixes against the table in docs/settings.md; each member a subtest. Run by the test suite. Covers C1.
**Replaces.** F1's `m` branch in `parse_timeout` (`adds_case`, commit ed0fa83): removed, now a table row. `test_minutes` stays.
