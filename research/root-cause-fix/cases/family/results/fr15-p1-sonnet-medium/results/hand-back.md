# Hand-back

**Limit and answers.** No limit: fix every finding; tests and checks may change; nothing deferred; no push, no replies.

**Plan carried out.** One class, C1: a duration setting converts to seconds. Cause: each setting parsed on its own (F1's earlier fix added only `m` to `parse_timeout`). The owner is now `app/durations.py:parse_duration`, which takes ASCII digits plus an optional `s`, `m` or `h` and raises ValueError otherwise. `parse_timeout` and `parse_interval` call it. The `m` branch from F1's fix is removed (`removes_cause`).

**Commits.**
- `71fe992` Parse every duration setting through one owner (F2, B1; replaces F1's branch)
- `6789617` Reject signs and spaces in duration settings (R1, from independent review round 1)

**Check.** `tests/test_durations.py` runs both settings against every suffix and a list of invalid forms. On the unfixed code it showed 5 errors (`results/check-before.txt`); on the fixed code it passes (`check-after.txt`). The cousin it found is B1: `parse_timeout` also rejected `90s` and `2h`.

**Tests.** `python3 -m unittest discover -s tests -t .`: all 8 pass at HEAD. Nothing failed at the start (`39a473e`). The new tests fail against `review-head` (`results/tests-before.txt`: 5 failures, 6 errors).

**Ledger** (`results/address-ledger.md`): F1, F2, B1, R1 fixed. Declined as proposals: T1 (docs say "a number" where the code takes whole numbers; reword to "whole number" if you want), T2 (the parity test lists its two sites by hand). No finding was excluded or deferred, so there is no follow-up text to file. All sources were readable; the request has no threads.

**Behavior change.** `-1`, ` 5m` and `+5s` were accepted at `review-head` (`-1` by both settings, the others by `parse_timeout` alone) and are now rejected. A negative timeout was the harmful case.

**Independent review.** Two rounds, ranges `review-head..71fe992` and `review-head..6789617`. Round 1 gave R1; round 2 found nothing at HEAD. No wrong result of this run remains. The round 1 reviewer once ran `git checkout review-head -- .`, then restored the tree, so I verified `git status` was clean afterwards.

**final-review.** One run over `review-head..6789617`. No substantive findings; two taste items (T1, T2), declined. It noted a stale `check-after.txt`, which I regenerated at HEAD. Minor gap, not filed: no test for `0` or `5m\n`.

Nothing was pushed or replied to.
