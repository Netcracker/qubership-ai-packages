# Plan (request 1, start 5ac5f35)

## C1: how a duration setting becomes seconds

**Rule.** A duration setting (`timeout`, `retry_interval`) is a whole number of seconds with an optional suffix `s`, `m`, or `h`, and converts to seconds (x1, x60, x3600); any other suffix is refused with ValueError.
**Findings.** F2 (`parse_interval("2h")` raises). F1 of the earlier round is the same decision (`parse_timeout` handles `m` only).
**Change.** One owner, `app.config.parse_duration`, with a table of unit multipliers. `parse_timeout` and `app.scheduler.parse_interval` call it and lose their own conversion. `removes_cause`.
**Layer.** One owner of the computation that both settings go through. A type does not apply: settings arrive as str.
**Cousins.** Searched `app/` for `int(`/`endswith`: `parse_port` (a port, not a duration, stays), `next_retry` (calls parse_interval). `docs/settings.md` already states the rule. Outside `app/`: nothing else reads settings.
**Axes.** Setting parser: timeout, interval. Suffix: none, `s`, `m`, `h`. Invalid suffix.
**Tests.** `tests/test_durations.py`: each parser x `90`, `90s`, `5m`, `2h` (literals), and `5d` refused by each. Existing `test_minutes`, `test_seconds`, `test_interval_seconds` stay.
**Boundary.** `5d` is refused: a fix that drops any trailing letter would accept it.
**Check.** The same file is the check: it runs each duration parser of the class over every suffix, as a case per parser and input. Covers C1. Runs in `python3 -m unittest discover -s tests -t .`. A source-level guard gets none: two members, and the fix leaves one function that computes the property.
**Replaces.** The `endswith("m")` branch the fix of F1 added to `parse_timeout` (`adds_case`): removed, a table entry now. `test_minutes` stays.
