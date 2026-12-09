| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | parse_interval rejects a retry interval with a unit suffix. | fixed | `app/scheduler.py:parse_interval` delegates to `app/config.py:parse_duration`; `tests/test_durations.py` `test_retry_interval_in_hours`, `test_valid_forms` |
| B1 | major | C1 | Cousin of F2: parse_timeout rejected the `s` and `h` suffixes. | fixed | same owner; `tests/test_durations.py` `test_valid_forms` |
| B2 | minor | C1 | Cousin of F2: parse_timeout accepted forms `int()` accepts (`5 m`, `-5`, ` 90`, `9_0`, non-ASCII digits) as durations. | fixed | `parse_duration` matches `[0-9]+` plus a suffix; `tests/test_durations.py` `test_invalid_forms` |
| B3 | minor | C1 | Cousin of F2 (from final review): docs/settings.md promised "a number", but only whole numbers parse, before and after. | fixed | `docs/settings.md:9` and the `tests/test_durations.py` docstring say "a whole number" |
