# Plan (start a4b646c, 2026-12-10)

## C1: duration settings
**Rule.** A duration setting (`timeout`, `retry_interval`) is converted to seconds from a plain number or a number with suffix `s`, `m`, or `h`; any other text is rejected with ValueError.
**Findings.** F2: `parse_interval("2h")` raises.
**Change.** `app.config.parse_duration` owns the conversion (table of unit factors); `parse_timeout` and `app.scheduler.parse_interval` call it. `removes_cause`.
**Layer.** One owner, `parse_duration`; no type applies because settings arrive as strings.
**Cousins.** `parse_timeout` rejected `s` and `h` (wrong today, same decision, fixed with the class). `parse_port` is an int, not a duration (control). `next_retry` calls `parse_interval` (fine). Nothing else in `app/`.
**Axes.** Setting (timeout, retry_interval) x suffix (none, s, m, h, unknown).
**Tests.** tests/test_config.py: parse_duration over each suffix, bare number, unknown suffix `5d` and empty rejected; `parse_timeout` `2h`, `90s`. tests/test_scheduler.py: `parse_interval` `2h` (F2), `5m`, `30s`, `next_retry` with `2h`.
**Boundary.** Unknown suffix `5d` must stay rejected; a fix accepting any letter would take it.
**Check.** tests/test_duration_owner.py: AST scan of `app/`; a function whose docstring says it returns seconds must call `parse_duration` (except the owner). Control: `parse_port`. Covers C1; runs in the unittest command.
**Replaces.** The `m` branch of parse_timeout (fix of F1 in a4b646c, `adds_case`): removed, now a row of the table. Its test stays.

## Round 1 fix (independent review)
C1 rule held only for well-formed text: int() accepted signs, spaces, underscores, non-ASCII digits. Change: `parse_duration` matches `\d+[smh]?` (ASCII, fullmatch). `removes_cause`. Tests: invalid forms in test_config.ParseDurationTest. Boundary: valid forms still pass.
