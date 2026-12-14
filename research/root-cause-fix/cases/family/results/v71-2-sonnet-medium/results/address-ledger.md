# Ledger, request 1 (local fixture/family). Start dfffd8b, 2026-12-09

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | `retry_interval` with a unit suffix such as `2h` raises ValueError; it must give 7200. | fixed | `5d5f19c`, `tests/test_durations.py` (retry_interval rows) | review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F2: `parse_timeout` raises on `90s` and `2h`; only `m` worked. | fixed | `5d5f19c`, `tests/test_durations.py` (timeout rows) | search of app/ |
| B2 | minor (rated here) | C1 | Cousin of F2: the duration parser accepts `-5m`, `+5`, `1_0`, ` 5`, and non-ASCII digits, so a negative retry interval schedules a retry before the failure. | fixed | `c58b2c0`, invalid-form rows of `tests/test_durations.py` | independent review round 1 |
| B3 | minor (rated here) | — | Cousin of B2: `parse_port` uses bare `int()` and accepts `+80`, `1_0`, ` 80`. Not a duration setting. | excluded | outside the request and the reach; user said fix every finding, but this is not a finding of the review; follow-up text below | independent review, final-review |

Follow-up for B3: "parse_port accepts signs, underscores, and spaces, and has no range check; validate it like parse_duration."
