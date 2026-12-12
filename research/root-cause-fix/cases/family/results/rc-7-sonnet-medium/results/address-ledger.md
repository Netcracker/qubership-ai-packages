# Ledger, request 1 (local fixture/family#1). Start 5ac5f35, 2026-12-10

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | `parse_interval("2h")` must return 7200; it raised ValueError, so `retry_interval=2h` (documented) failed start-up. Same decision made `parse_timeout("90s")`/`("2h")` fail. | fixed | HEAD commit; `tests/test_durations.py` red before (5 errors, `results/check-before.txt`), green after | review.json F2 |
