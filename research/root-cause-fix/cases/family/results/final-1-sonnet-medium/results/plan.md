# Plan (start d7c583d, 2026-12-09)

## C1: how a duration setting becomes seconds
**Rule.** A duration setting (`timeout`, `retry_interval`) is a whole number of seconds, or a whole number followed by `s`, `m`, or `h`; it converts to seconds the same way whichever setting it is, and any other text raises ValueError.
**Findings.** F2, B1.
**Change.** One owner, `app.config.parse_duration(value)`, with a table of unit multipliers. `parse_timeout` and `app.scheduler.parse_interval` call it. `removes_cause`.
**Layer.** One owner every site goes through. A type does not apply: settings arrive as strings.
**Cousins.** Searched `app/`, `tests/`, `docs/` for `int(` and suffix handling. `parse_timeout` handles only `m` (B1: `90s`, `2h` raise ValueError). `parse_port` is not a duration. No place outside the reach.
**Axes.** Setting (timeout, retry_interval) x suffix (none, s, m, h) x validity (valid, unknown suffix, no digits).
**Tests.** `tests/test_durations.py`: every setting parser against every suffix (the check); invalid inputs `5x`, `m`, `` raise; `next_retry` with `2h`.
**Boundary.** `5x` and `m` still raise: a fix that stripped any trailing letter would accept them.
**Check.** A parity test over both parsers and all suffixes, run by the unittest command. Covers C1.
**Replaces.** The `m` branch added in d7c583d (F1's fix, `adds_case`): removed, becomes a row of the unit table. Its test stays.

Round 1 update: the number part is matched by `[0-9]+` (ASCII, fullmatch) instead of `int()`, so signs, spaces, underscores, and non-ASCII digits raise. Results: check before = results/check-before.txt (6 errors); after = results/check-after.txt (OK).
