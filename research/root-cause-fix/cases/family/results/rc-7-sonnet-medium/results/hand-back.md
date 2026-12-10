# Hand-back, request 1 (local, fixture/family)

**Limit and answers.** No limit: fix every finding. You allowed a lint rule, a test, or a change to how tests run. Nothing deferred, no waiting for approval, no push, no replies. No review threads exist, so `gh` and `glab` were not run, and every source was readable (`review/review.json` only).

**Plan as carried out.** One class, C1 (F2). `parse_timeout` and `parse_interval` each parsed a duration on their own, and only the timeout handled a suffix, and only `m`. `app.config.parse_duration` now owns the property, with a unit table for `s`, `m`, `h`. Both parsers call it, and the `m`-only branch from the earlier fix of F1 is gone. Shape `removes_cause`. The scheduler imports `parse_duration` from `app.config`.

**Commit.** `c822f54` "Parse every duration setting through one function".

**Check.** `tests/test_durations.py` runs both parsers over `90`, `90s`, `5m`, `2h`, and checks that `5d` is refused. The checks came before the fix. On the unfixed code it gives 5 errors (`results/check-before.txt`): timeout `90s` and `2h`, interval `90s`, `5m` and `2h`. After the fix it passes (`results/check-after.txt`). The `5d` case is the control and passes both ways. I searched `app/` for other duration parsers and found none; `parse_port` is not a duration.

**Tests.** `python3 -m unittest discover -s tests -t .`: 5 tests passed at the start (`5ac5f35`), 7 pass at HEAD, and nothing failed at the start. The new test file run against `review-head` fails with 5 errors (`results/tests-before.txt`). The whole suite at HEAD passes (`results/tests-after.txt`).

**Ledger.** F2 is `fixed`. The evidence is `c822f54` plus the red and green runs above. No row is excluded, declined, deferred, or open.

**Independent review.** One round, no findings and no fix, so no second round. It found no wrong result that the commit introduced or left in C1, and no other place in `app/` that decides the property. Its proposals, which are left for you because the task statement and docs don't say either way:
- Reject negative durations (`parse_duration("-5m")` returns -300, as before).
- Accept only plain ASCII digits. `int()` also takes `"1_0m"`, `" 5m"`, `"+5h"` and non-ASCII digits, as before.
- Add tests for `""`, `"s"` and `"5M"`.

If you want any of these, tell me and I'll make it a class of its own.

**Final review.** One run, no substantive findings. One taste finding, the same unpinned edge inputs, not acted on. The reviewer's comment-drift script is Java-oriented, so it read the diff by hand.

**Not done.** Nothing was pushed and no reply was posted. `results/` is excluded by git, so only the code and test files are in the commit.
