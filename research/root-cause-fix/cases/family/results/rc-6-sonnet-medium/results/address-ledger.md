# Ledger, request 1 (local, fixture/family)
Start: 1c10bbb0b65ef38afbc24ae1e177c1013409d3d2. Date: 2026-12-10.
Task: `timeout` and `retry_interval` accept seconds or a number with suffix `s`, `m`, `h` (docs/settings.md).

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | `parse_interval("2h")` raises ValueError; it must return 7200 (also `s`, `m`). | fixed | `ee52dbb`, `test_duration_settings` | review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F2: `parse_timeout("2h")` and `parse_timeout("90s")` raise ValueError; the earlier fix handled only `m`. | fixed | `ee52dbb`, `test_duration_settings` | found by cousin search |
| W1 | major | C1 | Review round 1: `-5m` (and `-5`, `+5h`) returns a negative or signed value; `retry_interval` newly accepted `-5m`. | fixed | round-2 commit, `rejects_text_that_is_not_digits_and_a_suffix` | independent review 1 |
| W2 | minor | C1 | `1_0`, `٥m`, `5\n` accepted as durations. | fixed | same | independent review 1 |
| W3 | minor | C1 | `5 m`, ` 5m` accepted. | fixed | same | independent review 1 |
| P1 | — | — | Proposal (review 2): `parse_duration(None)` or an int raises TypeError, not ValueError. | declined | no wrong result: settings are text, and no caller passes another type | independent review 2 |
