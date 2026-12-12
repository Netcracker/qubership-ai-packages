# Plan (start dfffd8b, 2026-12-09)

## C1: duration settings convert to seconds in one place

**Rule.** A duration setting is a whole number of seconds with an optional suffix `s`, `m`, or `h`; every duration setting converts it through one function, and any other text raises ValueError.
**Findings.** F2 (and B1, below).
**Change.** `app.config.parse_duration` owns the suffix table; `parse_timeout` and `scheduler.parse_interval` call it. `removes_cause`.
**Layer.** One owner of the computation. A type does not apply: settings arrive as strings.
**Cousins.** Searched `app/` for `int(` on setting values: `parse_port` is a port, not a duration (control, untouched). B1: `parse_timeout` rejects `90s` and `2h`, same faulty decision (per-setting suffix handling).
**Axes.** Setting (timeout, retry_interval) by form (plain, s, m, h) and invalid forms.
**Tests.** `tests/test_durations.py`, one subtest per setting and form.
**Boundary.** `5x` and `5M` stay refused: a fix that dropped any trailing letter would accept them.
**Check.** `tests/test_durations.py` is a parity test over every duration parser and form; run by `python3 -m unittest discover -s tests -t .`. Covers C1.
**Replaces.** The `m` branch in `parse_timeout` added by dfffd8b (fix of F1), `adds_case`: moved into the shared table. `test_minutes` stays.
