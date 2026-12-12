| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | parse_interval rejects a retry interval with a unit suffix. | fixed | `app/config.py` parse_duration, `app/scheduler.py:7`, test `tests/test_durations.py` |
| B1 | major | C1 | Cousin of F2: parse_timeout accepted only `m`, not `s` or `h`. | fixed | `app/config.py` parse_duration, `tests/test_durations.py` |
| B2 | minor | C1 | Found by independent review: `\d` accepted non-ASCII digits. | fixed | `[0-9]` in `app/config.py`, case `٥` in `INVALID` |
| B3 | minor | C1 | Found by final-review: the settings page said "a number" but only whole numbers parse. | fixed | `docs/settings.md:9` |
