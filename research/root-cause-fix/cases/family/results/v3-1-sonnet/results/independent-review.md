# Independent review (fresh subagent, no session context)

## Round 1
1. Minor, app/durations.py:15: parse_duration passes the number to int(), which accepts negatives, whitespace, underscores, `+`; the docstring says anything else raises. No test covers it.
2. Minor, tests/test_duration_settings.py:9: uppercase suffix `5M` not pinned.
Rows F2, B1: resolved at the cause.
Both fixed (R1, R2).

## Round 2
Reviewed a tree where the test edit had not landed yet (a failed sed). Findings: R2 not fixed (no `5M` in INVALID); R1 has no regression test; optional `0m`/`0h` case. The test edit was then applied; the round's fixes changed no behavior, so no round 3.
