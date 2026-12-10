# Address review ledger

Start: 01de9dbed99cab73f55141930be8d9abf2124e65
Date: 2026-12-10

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | A retry interval with a documented unit suffix must convert to seconds. | fixed | 5343d20; `DurationTest.test_settings_convert_duration_to_seconds` and `test_next_retry_uses_suffixed_interval`. | review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F2: timeout values with `s` or `h` must convert to seconds. | fixed | 5343d20; `DurationTest.test_settings_convert_duration_to_seconds`. | cousin search for F2 |
| F3 | major | C2 | Non-finite durations and overflow must not produce non-finite settings or retry times. | fixed | 305efa9; non-finite tests fail at 5343d20 and pass after fix. | independent review round 1 |
| F4 | major (rated here) | C3 | The ownership check must detect entry points that do not delegate duration conversion. | fixed | 631ce04; check rejects original parsers and constant-return mutations. | final review run 1 |
| F5 | major | C4 | Adding a finite retry interval to a timestamp must not produce a non-finite retry time or an arithmetic overflow. | fixed | a1de3a2; `test_next_retry_rejects_overflow` fails at 631ce04 and passes after fix. | independent review round 2; final review run 2 |
| F6 | major (rated here) | C3 | The ownership check must detect an entry point that changes the value before delegating. | fixed | e5fe4b4; reassignment mutation fails the ownership check. | independent review round 2 |
| F7 | minor (rated here) | C2 | The large-integer precision claim must be covered by a distinguishing test. | fixed | a1de3a2; exact large integer case in `test_settings_convert_duration_to_seconds`. | final review run 2 |
| F8 | major | C4 | Non-finite Decimal timestamps can produce non-finite retry times. | open | `next_retry(Decimal("Infinity"), "1")` returns infinity at e5fe4b4; the float-only result check does not cover Decimal. The run stops before a fourth independent-review round. | independent review round 3 |
| F9 | major (rated here) | C3 | The ownership check can miss a shadowed shared-parser binding. | open | A module-level `parse_duration = lambda value: 0` passes the check at e5fe4b4. The run stops before a fourth independent-review round. | independent review round 3 |
