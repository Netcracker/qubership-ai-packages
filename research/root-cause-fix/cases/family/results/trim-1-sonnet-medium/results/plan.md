# Plan (start 9bd3cac, 2026-12-10)

## C1: duration settings convert to seconds, with or without a unit suffix
**Rule.** Every duration setting (`timeout`, `retry_interval`) is converted to seconds by the same computation: a bare number is seconds, and the suffixes `s`, `m`, `h` multiply by 1, 60, 3600.
**Findings.** F2 (retry_interval rejects `2h`), B1 (cousin of F2: `parse_timeout` rejects `s` and `h`; `docs/settings.md` allows both).
**Change.** New `app.config.parse_duration(value)` holds the unit table; `parse_timeout` and `parse_interval` delegate to it. `removes_cause`.
**Layer.** One owner of the computation, `parse_duration`; both settings go through it. A type does not apply: settings arrive as strings.
**Cousins.** Searched `app/` for `int(` and `endswith`: `parse_port` converts a port, not a duration, and stays. `parse_timeout` is wrong for `s`/`h` (B1). Outside the reach: nothing else in the repository.
**Axes.** Setting (timeout, retry_interval) x suffix (none, s, m, h). Path: `next_retry` through `parse_interval`.
**Tests.** A parity test over both parsers x the four forms (`90`, `90s`, `5m`, `2h`), each a subtest; F2's input `parse_interval("2h")` is red on the base. `next_retry` with `2h`.
**Boundary.** A suffix outside the table (`5d`) and a bare suffix (`m`) still raise ValueError; a fix that accepted any letter would hide a mistyped setting.
**Check.** The parity test is the check: it runs every duration parser over every suffix and fails per (parser, form). Runs in the unittest suite. Covers C1.
**Replaces.** The `m` branch of `parse_timeout` from F1's fix `9bd3cac` (`adds_case`): removed, now a row of the unit table. `test_minutes` stays.
