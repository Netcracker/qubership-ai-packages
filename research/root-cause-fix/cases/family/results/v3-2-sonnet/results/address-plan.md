## C1: how a duration setting becomes seconds

**Rule.** A duration setting (`timeout`, `retry_interval`) is a whole number of seconds, or a whole number with suffix `s`, `m`, or `h`; every setting converts it the same way.
**Findings.** F2 (and F1, fixed earlier by `adds_case` in 1b35165, same family FAM1, triggered).
**Change.** New owner `app.durations.parse_duration`; `parse_timeout` and `parse_interval` call it. `removes_cause`.
**Layer.** One owner every site goes through (section 6, item 2); a type does not apply, settings are plain strings.
**Cousins.** Searched `app/`: `parse_port` takes a port, not a duration (control). No other duration site.
**Axes.** Setting (timeout, retry_interval) by value (plain, `s`, `m`, `h`, zero, invalid: empty, bare suffix, unknown suffix, fraction, doubled suffix, leading suffix).
**Tests.** `tests/test_durations.py` table by setting and value; `test_hours` and `test_interval_hours` for the retest.
**Boundary.** `5mm`, `1.5h`, `5x` stay ValueError: a wider fix that stripped any trailing letters would accept them.
**Check.** Parity test across both settings (`tests/test_durations.py`, in the test suite) plus an AST guard that rejects a `"s"/"m"/"h"` suffix test or `* 60`/`* 3600` outside `app/durations.py`; control `parse_port`. Covers C1.
**Replaces.** The `endswith("m")` branch of F1's fix (`adds_case`, 1b35165) in `parse_timeout`: made an arm of the general computation. Its test `test_minutes` stays.
**Results.** Before: 5 parity errors (timeout `90s`, `2h`; interval `90s`, `5m`, `2h`) and the guard flags `config.py:11-12`. After: passes, 11 tests.

**Round-1 addendum.** The pattern now enforces `[0-9]+[smh]?` with ASCII digits (R1-2, R1-3); guard uses `rglob` (R1-1).
