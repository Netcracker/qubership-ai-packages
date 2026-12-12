## C1: converting a duration setting to seconds
**Rule.** A duration setting is a whole number with an optional `s`, `m`, or `h` suffix and converts to seconds; any other text raises ValueError.
**Findings.** F2, B1 (F1 earlier).
**Change.** New `app/durations.py:parse_duration`, one table of suffix factors. `parse_timeout` and `parse_interval` call it. `removes_cause`.
**Layer.** One owner of the computation (`parse_duration`); a type does not apply, the settings are strings.
**Cousins.** Searched `app/` for `int(` on settings: `parse_port` is a port, not a duration (control, unchanged). `parse_timeout` lacks `s`, `h` (B1).
**Axes.** Setting: timeout, retry_interval. Suffix: none, s, m, h, unknown. 
**Tests.** tests/test_durations.py: parity over both settings x {90, 90s, 5m, 2h}; `parse_duration` directly; invalid `5x`, `abc`, `m`.
**Boundary.** `5x` is rejected, not read as seconds; `parse_port("8080")` stays plain int.
**Check.** The parity test, over both sites and every suffix, fails per member on the old code; runs in unittest discover. Covers C1.
**Replaces.** The `m` branch F1 added to `parse_timeout`: removed, now a table row. `test_minutes` stays.
**Round 1 addition (R1).** `parse_duration` matches `[0-9]+[smh]?` with fullmatch instead of leaning on `int()`. Boundary: `5m` stays valid. `-1`, ` 5m`, `+5s` were accepted before and are now rejected; docs say "a number".
