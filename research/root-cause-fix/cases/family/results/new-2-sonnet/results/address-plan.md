Limit: none (fix every finding). No deferrals. No questions open.

## C1: a duration setting is converted to seconds by one parser per setting

**Rule.** Every duration setting (`timeout`, `retry_interval`) converts to seconds by the same rule: a number, or a number with `s`, `m` or `h`; any other suffix is an error.
**Findings.** F2 (and F1 of the earlier round, the `m` case added to `parse_timeout`).
**Change.** New `parse_duration` in `app/config.py`, with a table of unit multipliers; `parse_timeout` and `scheduler.parse_interval` delegate to it. `removes_cause`.
**Layer.** One owner of the computation that both settings go through (`parse_duration`). A type does not apply: no type checker runs.
**Cousins.** Searched `app/`: `parse_timeout` (fixed `m` only, wrong for `s`, `h`), `parse_interval` (reported), `parse_port` (a port, not a duration; stays `int`; control).
**Axes.** Setting (timeout, retry_interval) by form (bare number, `s`, `m`, `h`, unknown suffix, empty).
**Boundary.** An unknown suffix (`5d`) and an empty value still raise ValueError; `parse_port` is untouched.
**Check.** `tests/test_durations.py`: a parity test over setting x form, each combination a subTest, against the table in docs/settings.md. Run on the unfixed code it fails for the timeout `s`/`h` and interval `s`/`m`/`h` combinations. Runs in the unittest suite. Covers C1.
**Tests.** The same file; retest of F2 is `parse_interval("2h") == 7200`.
**Replaces.** F1's `endswith("m")` branch in `parse_timeout` (commit 4dcff73): becomes the `m` entry of the general table. Its test `test_minutes` stays.
