# Hand-back

**Limit and answers.** Fix every finding; tests and test tooling may change; nothing deferred; go on without approval; no push, no replies.

**Plan.** One class, C1: a duration setting is converted to seconds by one function. The owner is now `app/durations.py` `parse_duration`; `parse_timeout` and `parse_interval` delegate to it (`removes_cause`). The `m` branch from F1's fix is gone, now a row of the unit table. Cousin: `parse_timeout` also rejected `s` and `h` (B1). `parse_port` is not a duration and is unchanged.

**Check.** `tests/test_durations.py` crosses both settings with the valid and invalid inputs, and `test_settings_agree` requires the two parsers to give the same result for every input. It runs in the normal test command. Before the fix it fails (`results/check-before.txt`: 15 failures, 8 errors); after, it passes (`results/check-after.txt`).

**Ledger.** F2, B1, R1-1 (the number was parsed by `int()`, which accepted signs, spaces, `_` and non-ASCII digits), FR1-1, FR1-2, FR2-1, FR2-2 fixed. R1-2, R1-3, FR1-3, FR1-4, FR2-3 disputed as taste or out of contract, with evidence. Nothing deferred or excluded. See `results/address-ledger.md`.

**Behavior change to know about.** Negative values (`-5`), spaces and `+5` were accepted by `timeout` and `retry_interval` before and are now rejected with ValueError. A non-string setting now raises TypeError.

**Reviews.** Independent review by a fresh subagent took three rounds: round 1 found R1-1, round 2 none, round 3 a stale red-run file (re-recorded). final-review ran twice; its substantive findings were fixed, and the second run's two were docstring and ledger only. Tests pass: 9 run, all OK. Not pushed; no replies. Commits: f39a1e0, 9ea7940, e5bc59e, cf0e71c.
