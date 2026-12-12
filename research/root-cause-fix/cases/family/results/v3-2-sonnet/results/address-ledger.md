| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | parse_interval rejects a retry interval with a unit suffix. | fixed | `app/durations.py`, `app/scheduler.py:7`, test `test_interval_hours`, `tests/test_durations.py` |
| R1-2 | minor | C1 | Round 1: negative values such as `-5m` are accepted. | fixed | `app/durations.py` pattern, `INVALID` in `tests/test_durations.py` |
| R1-3 | minor | C1 | Round 1: whitespace, `+`, digit underscores, and non-ASCII digits are accepted. | fixed | same pattern and tests |
| R1-1 | minor | C1 | Round 1: the guard skips subpackages and other spellings. | fixed | `rglob` in `tests/test_durations.py`; other spellings are caught by the parity test |
| R1-4 | nit | — | Round 1: a non-string value raises TypeError, not ValueError. | disputed | settings are read as strings, `docs/settings.md`; no caller passes another type |
| R1-5 | nit | — | Round 1: no scheduler or config test for every suffix. | disputed | `test_valid_values_in_every_setting` covers each setting by each suffix |
