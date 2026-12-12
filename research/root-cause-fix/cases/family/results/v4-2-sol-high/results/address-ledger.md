# Address-review ledger for local fixture/family request 1

Date: 2026-12-08. Start: `fe21bfb070855e1bf385444c4215e6cd5eb8a836` (`review-head`). Base: `db06f3ea25d592f8701424ff4ad89e1dd0cc6617` (`review-base`).

The review source is `review/review.json`. The user supplied the task statement and confirmed that the request has no review threads.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | — | C1 | The earlier timeout parser rejects a minutes suffix such as `5m`. | already fixed | `fe21bfb` accepts `5m`, and `ParseTimeoutTest.test_minutes` covers it. | `review.json` FAM1 history |
| F2 | major | C1 | A retry interval of `2h` raises `ValueError` where the scheduler needs 7200 seconds. | fixed | The seconds, minutes, and hours suffix tests in `RetryIntervalSettingsTest` and `SchedulerTest` fail at the start and pass after `015bd1b`. The ownership check identifies the retry site at the start. | `review.json` F2 |
| B1 | major (rated here) | C1 | Cousin of F2: the timeout rejects the documented seconds and hours suffixes. | fixed | `TimeoutSettingsTest.test_seconds_suffix` and `test_hours_suffix` fail at the start and pass after `015bd1b`. The ownership check identifies the timeout site at the start. | Search of both duration parsers |
| B2 | minor (rated here) | C1 | Cousin of F2: the timeout parser rejects a bare integer number of seconds while the retry parser accepts it. | fixed | `TimeoutSettingsTest.test_integer_seconds` reports `AttributeError` for integer `90` at the start and asserts 90 seconds after `015bd1b`. The pre-F1 timeout parser accepted the input. | Search of both duration parsers and F1 history |
| F3 | minor | C2 | The ownership check raises `AttributeError` on Python 3 interpreters without `ast.unparse`. | fixed | Discovery with `ast.unparse` removed reports two errors before `03a1092` and passes after it. The revised check still flags both original parser bodies. | Independent review round 1 |
| F4 | minor (rated here) | C3 | The settings page and parser docstrings leave the integer input formats unclear. | fixed | `1f90336` states the integer forms and suffixes in the settings page and all three duration parser docstrings. The existing named behavior cases cover each documented format. | Final review run 1, item 1 |
| F5 | minor (rated here) | C4 | The new test cases require `TestCase.subTest`, an API absent from the earlier unittest discovery range. | fixed | Discovery with `TestCase.subTest` and `ast.unparse` removed produces four errors before `e74610e` and passes all 31 named tests after it. The revised ownership check still reports both original parser bodies in that environment. | Final review run 1, item 3a |
| F6 | minor (rated here) | C5 | The parser tests allow a regression in which fractional numeric text such as `1.5m` is accepted. | fixed | A variant using `float` in the duration parser passes all 31 prior cases. After `2827069`, the four fractional-text tests fail on that variant and the real parser passes all 35 tests. | Final review run 2, item 3 |
