# final-review

## Run 1 (over HEAD c2c70a5, fresh subagent)

Findings: none substantive. F2 verified fixed (`app/scheduler.py`, `app/durations.py`, `test_interval_hours`, `tests/test_durations.py`); F1 replaced by the shared parser.
Taste points, not requests: a trailing newline (`"5\n"`) is not in `INVALID` (rejected by `fullmatch`); leading zeros (`"007h"`) are accepted and untested; the scan guard is heuristic and the parity test is the real guard; the scheduler and config tests repeat a few conversions.
No place outside `parse_duration` decides the property; tests cover setting by value.
