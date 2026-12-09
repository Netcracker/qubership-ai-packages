# Ledger, request 1 (local, fixture/family), start 02eabaa, 2026-12-08

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | — | C1 | `parse_timeout` must accept the `m` suffix. | already fixed | `02eabaa` removed it; `973e201` made it a row of the shared table | review.json FAM1 round 1 |
| F2 | major | C1 | `parse_interval("2h")` must return 7200; it raised ValueError. | fixed | `973e201`, `tests/test_durations.py` | review.json F2 |
| B1 | minor (rated here) | C1 | Cousin of F1: `parse_timeout` still rejects `s` and `h`, which docs/settings.md allows. | fixed | `973e201`, `tests/test_durations.py` | cousin search |
| R1 | major (rated here) | C1 | Round 1: `parse_duration` accepts a sign, underscores, whitespace and non-ASCII digits (`-5m` gives -300), so the rule's whole-number form fails. | fixed | HEAD commit after `973e201`; `INVALID` cases in `tests/test_durations.py` | independent review round 1, finding 1 |
| R2 | — | C1 | Round 1 / final-review: a non-string setting raises TypeError in `parse_duration`; `int` and `bytes` values used to work in `parse_interval`. | answered | Settings are text (`docs/settings.md`, the `str` `parse_port`); non-string input is outside the task. The behavior change for `int`/`bytes` is real and is now pinned by `test_settings_are_text`. | independent review round 1 finding 2; final-review run 1 |
| R3 | — | C1 | Round 1: `test_minutes` duplicates the `5m` table row. | declined | no wrong result; the earlier fix's test stays by root-cause-fix section 8 | independent review round 1, finding 3 |
