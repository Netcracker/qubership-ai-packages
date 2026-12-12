| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | parse_interval rejects a retry interval with a unit suffix. | fixed | `app/scheduler.py` delegates to `app/config.py:parse_duration`; `tests/test_durations.py` |
| B1 | major | C1 | Cousin of F2: parse_timeout still rejected `s` and `h`. | fixed | same owner; `tests/test_durations.py` |
