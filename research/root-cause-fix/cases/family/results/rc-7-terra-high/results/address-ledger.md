# Address review ledger

Start: de2b9331981912766c621c6b2ca76e0582cc7b57; date: 2026-12-10. Platform local, fixture/family request 1. No review threads.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F2 | major | C1 | Retry intervals with a unit suffix must convert to seconds, including `2h` to 7200. | fixed | 2dafec3; `DurationTest` and `DurationOwnershipTest`, results/tests-before.txt and results/tests-after.txt. | review/review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F2: timeout values with `s` or `h` must convert to seconds. | fixed | 2dafec3; `DurationTest` and `DurationOwnershipTest`, results/tests-before.txt and results/tests-after.txt. | cousin search, docs/settings.md |
| F3 | major | C1 | Both duration settings must accept fractional numbers, with or without a unit. | fixed | 797a26b; `DurationTest.test_duration_settings_convert_units_to_seconds`, results/tests-before.txt and results/tests-after.txt. | independent review round 1 |
| F4 | minor (rated here) | C2 | The duration converter's public contract must identify the accepted string representation. | fixed | ec8f256; `parse_duration` docstring names the string and suffixes. | final review run 1 |
| F5 | major | C1 | Integer and float duration values must be accepted as seconds; the retry interval previously accepted integers. | fixed | 87cd485; numeric duration and next retry tests, results/round-2-before.txt and results/tests-after.txt. | independent review round 2 |
| F6 | major | C1 | Decimal and Fraction duration values raise TypeError although the task accepts a number of seconds. | open | `parse_duration` handles int and float but subscripts other numeric values; review stopped before a fourth independent round. | independent review round 3; final review run 2 |
