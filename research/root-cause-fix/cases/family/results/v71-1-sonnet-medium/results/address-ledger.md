# Ledger: request 1, start 38e5997, 2026-12-09

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | `parse_interval("2h")` must return 7200 and raises ValueError. | fixed | 7996f3c, `tests/test_duration_settings.py` fails before, passes after | review.json F2 |
| B1 | major | C1 | Cousin of F2: `parse_timeout` rejected `s` and `h` suffixes, as the docs allow. | fixed | 7996f3c, same test | search |
