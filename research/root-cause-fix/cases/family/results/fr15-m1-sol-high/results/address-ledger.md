# Address review ledger: fixture/family #1

Platform: `local`. Date: 2026-12-11. Start: `4b0860fde3f410d851e203fdad05eee67a163feb` (`review-head`). Base: `review-base`. Source: `review/review.json`; this request has no review threads.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | `parse_interval("2h")` raises `ValueError`; the documented retry interval is 7200 seconds. | fixed | `9beb9f8`; `test_retry_interval_converts_unit_suffixes` and `test_next_retry_with_hours` fail before and pass after. | `review/review.json` F2 |
| B1 | major (rated here) | C1 | Cousin of F2: `parse_timeout("90s")` and `parse_timeout("2h")` raise `ValueError`; the documented timeouts are 90 and 7200 seconds. | fixed | `9beb9f8`; both subtests of `test_timeout_converts_second_and_hour_suffixes` fail before and pass after. | C1 cousin search; `review/review.json` FAM1 |
| B2 | minor (rated here) | C1 | Cousin of F2: `parse_timeout(90)` raises `AttributeError`; an integer number of seconds should return 90. | fixed | `9beb9f8`; the timeout subtest of `test_settings_accept_integer_seconds` fails before and passes after. | C1 cousin search and regression run |
| F1 | — | C1 | The timeout must accept minutes: `parse_timeout("5m")` returns 300. | already fixed | `4b0860f` adds the minute branch and `ParseTimeoutTest.test_minutes`; that test still passes with the shared unit table. | `review/review.json` FAM1; `4b0860f` |
| F3 | minor (rated here) | C2 | The shared parser's docstring omits the integer requirement for text, which may lead a caller to pass `"1.5h"` and get `ValueError`. | fixed | `486b7ea`, `app/durations.py:7`: states the integer grammar and `ValueError`; the module AST is identical after removing the `parse_duration` docstring from both revisions, and the full suite passes. This row was added after final review run 1. | Final review run 1, item 1 |
