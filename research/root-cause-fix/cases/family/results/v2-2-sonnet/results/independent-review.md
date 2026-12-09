# Independent review (fresh subagent, no session context)

## Round 1
1. `app/durations.py:15-16` (minor). `parse_duration` hands the numeric part to `int()`, so it accepts negative durations (`-5`, `-5m`), whitespace, a sign, underscores (`1_0m`) and non-ASCII digits. The docstring says "anything else" raises `ValueError`; `INVALID` has none of these cases. A regex such as `\d+[smh]?` would fix it.
2. `app/durations.py:14` (nit). A non-string `value` raises `TypeError`, not the documented `ValueError`.
3. `tests/test_scheduler.py:9-11`, `tests/test_config.py:11-17` (nit, churn). Partly repeat `tests/test_durations.py`.
Ledger rows F2, B1: cause resolved. No third duration parser.

## Round 2
Findings: none. F2, B1, R1-1: cause resolved. R1-2, R1-3: agrees with the dispute.

## Round 3
1. minor, `results/tests-before.txt` (FR1-2). Stale: it shows 8 errors and 1 failure, with no `test_invalid_durations_raise` failures; against `review-head` the current test file gives 15 failures and 8 errors. Re-record it. The decimal case `1.5m` is a regression guard, not a red test; say so in the ledger.
2. none for code defects. F2, B1, R1-1, FR1-1: cause resolved. R1-2, R1-3, FR1-3, FR1-4: agrees with the dispute.
