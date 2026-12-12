# Plan (start 02eabaa, 2026-12-08)

## C1: how a duration setting becomes seconds
**Rule.** A duration setting (`timeout`, `retry_interval`) is a whole number of seconds, or a whole number followed by
`s`, `m`, or `h`; it converts to seconds the same way whichever setting it is, and any other text raises ValueError.
**Findings.** F2, F1 (earlier fix), B1.
**Change.** `app.config.parse_duration` owns the conversion (table of suffixes s/m/h). `parse_timeout` and
`app.scheduler.parse_interval` call it; the `m` branch of 02eabaa is removed. `removes_cause`.
**Layer.** One owner of the computation that both settings go through. A type does not apply: settings arrive as str.
**Cousins.** Searched `app/` for `int(` on settings and for `timeout`/`interval`: `parse_timeout` (wrong for `s`, `h`:
B1, same decision, fixed with the class), `parse_interval` (F2). `parse_port` is a port, not a duration: control.
No other callers. Outside the reach: none.
**Axes.** Setting (timeout, interval) by input (`90`, `90s`, `5m`, `2h`, `0`).
**Tests.** `tests/test_durations.py`: a table over both parsers and every input, plus invalid inputs.
**Boundary.** Unknown suffixes (`5x`, `5d`), a bare suffix (`h`), and empty text still raise ValueError: a fix that
stripped any trailing letter would accept them. `parse_port("8080")` is untouched.
**Check.** The same parity test: both parsers must agree on every input of the table, so a third setting or a
diverging parser is caught. Covers C1; runs in the unittest command.
**Replaces.** The `m` branch in `parse_timeout` (02eabaa, F1, `adds_case`): becomes the `m` row of the table. Its test
`test_minutes` stays.

**Round 1 amendment.** `parse_duration` matches `[0-9]+[smh]?` by full match; sign, underscore, whitespace, non-ASCII digits raise ValueError. Tests: those inputs added to INVALID.
