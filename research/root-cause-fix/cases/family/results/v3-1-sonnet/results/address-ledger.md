| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | parse_interval rejects a retry interval with a unit suffix. | fixed | `app/scheduler.py` delegates to `app/durations.py:parse_duration`; tests `test_duration_settings`, `test_durations` |
| B1 | major | C1 | Cousin of F2: parse_timeout still rejects `s` and `h`. | fixed | `app/config.py` delegates to the owner; `test_duration_settings` |
| R1 | minor | C1 | Independent review 1: `parse_duration` accepts negatives, whitespace, underscores, `+`. | fixed | `app/durations.py`, `INVALID` cases in `test_duration_settings` |
| R2 | minor | C1 | Independent review 1: uppercase suffix `5M` not pinned by a test. | fixed | `INVALID` has `5M` |
