# Ledger, request 1 (local, fixture/family). Start 9bd3cac, 2026-12-10.
Limit: none. User: fix every finding; tests/lint allowed; nothing deferred.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | `parse_interval("2h")` must return 7200; it raises ValueError. | fixed | `cc12033`, `test_every_duration_setting_accepts_every_documented_form` (retry_interval 2h), `test_next_retry_adds_an_interval_given_in_hours`; red before, green after | review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F2: `parse_timeout("30s")` and `parse_timeout("2h")` must return 30 and 7200; they raise ValueError. | fixed | `cc12033`, same test (timeout 90s, 2h); red before, green after | derived from F2 |
| P1 | — | — | Proposal (independent review): reject negative durations. | declined | no wrong result on an input the task statement accepts; the user's instruction was to fix every finding, and these are proposals, so the decision is left for the user to reverse | independent review round 1 |
| P2 | — | — | Proposal (independent review): reject odd `int()` spellings (`1_0s`, `+5m`, `5 m`) and test them. | declined | same reason as P1; 9bd3cac accepted them too | independent review round 1 |
