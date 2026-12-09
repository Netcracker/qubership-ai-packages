# Ledger, request 1 (local, fixture/family)
Start: 7679400, 2026-12-08. Limit: none; fix every finding.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | `parse_interval("2h")` (and `"30s"`, `"5m"`) raises ValueError; `retry_interval` must accept `s`, `m`, `h` as docs/settings.md says. | fixed | 3549d5b; `tests/test_durations.py` and `test_interval_hours` fail on 7679400 (results/check-before.txt) | review.json F2 |
| B1 | major | C1 | Cousin of F2: `parse_timeout` still rejects `h` and `s` (`"2h"`, `"90s"` raise ValueError). | fixed | 3549d5b; `tests/test_durations.py`, `test_hours` fail on 7679400 | derived from F2 (family FAM1) |
