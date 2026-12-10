# Ledger: fixture/family #1. Start d7c583d, 2026-12-09

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | — | C1 | `parse_timeout("5m")` must return 300 (earlier review round). | already fixed | d7c583d | review.json FAM1 round 1 |
| F2 | major | C1 | `parse_interval("2h")` must return 7200; it raised ValueError. | fixed | 9f85cf8, `test_durations`, `test_next_retry_with_hours` | review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F2: `parse_timeout("90s")` and `"2h"` raised ValueError. | fixed | 9f85cf8, `test_durations` | search |
| F3 | minor | C1 | Independent review round 1: duration parsing accepted `1_0m`, ` 5m`, `+5s`, `-5m`, non-ASCII digits. | fixed | 0e4b127, `INVALID` cases | independent review round 1 |
| P1 | — | C1 | Round 2 proposals: more negative cases (`5\n`, `5 `, `5S`, fullwidth digit). | fixed (taken, "fix every finding") | last commit | independent review round 2 |
| P2 | — | C1 | Final-review: zero and uppercase-unit cases untested; say "whole number" in docs. | fixed | last commit | final-review |
