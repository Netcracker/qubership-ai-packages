| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | parse_interval rejects a retry interval with a unit suffix. | fixed | `app/config.py` `parse_duration`, `app/scheduler.py:parse_interval`, test `test_interval_unit_suffixes` |
| B1 | major | C1 | Cousin of F2: parse_timeout rejected `90s` and `2h`, which docs/settings.md allows. | fixed | `parse_duration`, tests `test_seconds_suffix`, `test_hours` |
