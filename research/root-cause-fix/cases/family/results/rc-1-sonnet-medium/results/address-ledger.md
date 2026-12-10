# Ledger (start a4b646c, 2026-12-10)

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | `parse_interval("2h")` (and `30s`, `5m`) must return seconds; it raised ValueError. | fixed | ee041b0, `test_interval_suffixes`, `test_next_retry_with_hours`, `DurationOwnerTest` | review.json F2 |
| B1 | minor (rated here) | C1 | Cousin of F2: `parse_timeout` rejected `s` and `h`. | fixed | ee041b0, `test_hours`, `test_seconds_suffix` | found in this run |
| B2 | minor (rated here) | C1 | Cousin of F2: `parse_duration` via `int()` accepted `-5m`, `5 m`, `1_0m`, non-ASCII digits, which the documented form excludes. | fixed | a05e0a2, `test_rejects_unknown_suffix_and_empty` | independent review round 1 |
