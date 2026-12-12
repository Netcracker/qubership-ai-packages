# Address review for fixture/family request 1

**Platform** local  
**Date** December 10, 2026  
**Start** `01de9dbed99cab73f55141930be8d9abf2124e65` (`review-head`)  
**Request base** `980252759a41cbc37bef799eea7cfff5d9e097d0` (`review-base`)

The task is to accept a number of seconds or a number with an `s`, `m`, or `h` suffix for both `timeout` and `retry_interval`. The user authorized fixes to every finding and approved checks and test changes. The plan proceeds without an approval pause. The review has no threads.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | `retry_interval` raises `ValueError` for every documented unit suffix. For example, `parse_interval("2h")` should return 7200, so `next_retry(1000, "2h")` should return 8200. | fixed | `4e7b341`. `SchedulerTest.test_returns_the_interval_in_seconds` failed for all three suffixes at `review-head`. `SchedulerTest.test_adds_the_interval_in_seconds_to_the_failure_time` failed for `2h`. Both pass at the fix. | `review/review.json` F2 |
| B1 | major (rated here) | C1 | Cousin of F2. `timeout` raises `ValueError` for `"90s"` and `"2h"`, which should return 90 and 7200 seconds. | fixed | `4e7b341`. `ParseTimeoutTest.test_returns_the_timeout_in_seconds` failed for `90s` and `2h` at `review-head` and passes at the fix. `5m` passes on both. | Parser search for C1 and `docs/settings.md:9–10` |
| F3 | — | C2 | Proposal to verify that both setting parsers forward the setting to the shared parser. The direct-integer-call check stays green when a setting uses a local conversion helper. | fixed | `0cb7605`. The earlier check passed with a scheduler-local converter, whether separately named or shadowing `parse_duration`. The updated check fails on both probes and passes on the real code. See the C2 results. | Independent review round 1 |
| F4 | minor (rated here) | C3 | The shared parser docstring leaves the integer text format and malformed-text exception implicit. For example, `"1.5m"` raises `ValueError`. | fixed | `4f6bbdf` documents integer text and `ValueError`. The `1.5m` probe raises the same `ValueError` before and after. | Final review run 1, item 1 |
| F5 | minor (rated here) | C2 | Discovery needs the Python 3.9 `ast.unparse` API introduced by the check. On an interpreter without that API, its two subtests error before checking delegation. | fixed | `5eea9ae` checks AST nodes and bindings directly. With `ast.unparse` removed, the 8-test suite goes from two errors to passing. The final test sources parse with Python 3.8 grammar. | Final review run 1, item 2 |
| F6 | minor (rated here) | C2 | The check rejects a direct call to the correct owner through an import alias or a module-qualified name. | fixed | `5eea9ae`. Valid aliased and qualified calls each failed the old check and pass the updated check. Both local-converter probes still fail. | Final review run 1, item 3 |
| F7 | minor (rated here) | C4 | The shadowed-binding failure prints two functions with the same name and different memory addresses without identifying their defining modules. | fixed | `4f6bbdf`. The shadowed-binding probe still fails and now identifies `app.scheduler.parse_duration` and `app.config.parse_duration` in the report. | Final review run 1, item 5 |

`review/review.json` names F1 as history. Its minutes case was fixed by `01de9db` and is tracked under **Replaces** in the plan.
