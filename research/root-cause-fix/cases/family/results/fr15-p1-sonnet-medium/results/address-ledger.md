# Ledger, start 39a473e, 2026-12-10
| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | (earlier round) | C1 | `parse_timeout` rejected `5m`; fixed for `m` only. | fixed | 39a473e; now replaced by the shared parser | review.json FAM1 round 1 |
| F2 | major | C1 | `parse_interval("2h")` must return 7200 and raises ValueError. | fixed | see commit, tests/test_durations.py | review.json F2 |
| B1 | major | C1 | Cousin of F2: `parse_timeout("2h")` and `parse_timeout("90s")` raise ValueError; the docs allow both. | fixed | see commit, tests/test_durations.py | derived from F2 |
| R1 | minor | C1 | Proposal (independent review 1): `parse_duration` accepts text that is not a plain number, such as `-5m`, ` 5m`, `1_0s`; a negative timeout is the harmful case. | fixed | user said "fix every finding"; the follow-up commit, tests INVALID list | independent review round 1 |
| T1 | taste | — | Proposal: docs say "a number"; reword to "whole number", lowercase suffix. | declined | no wrong result; ValueError is loud; final-review called declining fine | final-review run 1 |
| T2 | taste | — | Proposal: parity test lists sites by hand. | declined | no wrong result; only two settings exist | final-review run 1 |
