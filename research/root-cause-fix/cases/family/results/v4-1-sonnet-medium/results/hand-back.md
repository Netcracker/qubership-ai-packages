# Hand-back, request 1 (local, fixture/family)

**Limit and answers.** Fix every finding; a lint rule, test, or test-run change allowed; nothing deferred; no wait for
approval; no push, no replies. Nothing was put to the user.

**Plan as carried out.** One class, C1: a duration setting becomes seconds in one place. `app.config.parse_duration`
now owns it (full match on `[0-9]+[smh]?`, ValueError otherwise). `parse_timeout` and `app.scheduler.parse_interval`
only call it. The one-off `m` branch from `02eabaa` is gone (the class was recurring). `parse_port` is untouched.

**Commits.**
- `973e201` Convert duration settings through one `parse_duration` (F2, B1, F1's case).
- `93657cf` Accept only whole ASCII numbers (R1, from independent review round 1).
- `d3e17b1` Pin that duration settings are text (test only, from final-review).

**Check.** `tests/test_durations.py` is a parity table over both parsers and every valid and invalid input. It found
the members before the fix (`results/check-before.txt`: 5 errors on `review-head` code) and passes after
(`check-after.txt`). The cousin it found: `parse_timeout` also rejected `s` and `h` (B1).

**Tests.** `python3 -m unittest discover -s tests -t .` passes at HEAD: 9 tests, OK (`tests-after.txt`). The new test
file against `review-head` fails (13 failures, 7 errors; `tests-before.txt`). Nothing failed at the start commit.

**Ledger.** F1 already fixed; F2, B1, R1 fixed; R2 answered (settings are text; a non-string raises TypeError, and
`int`/`bytes` values that `parse_interval` used to take now raise, which is outside the task and pinned by a test);
R3 declined (`test_minutes` duplicates a table row, no wrong result). Nothing excluded or deferred; no follow-up to
file. All sources were readable; there were no review threads.

**Independent review.** Two rounds. Round 1 found the loose number check (R1, fixed), plus R2 and R3. Round 2 found
nothing.

**Final-review.** One run. It found R2's evidence wrong (substantive); the row was corrected and the behavior pinned in
`d3e17b1`. No taste or churn findings. It was not repeated because the last commit adds a test and changes no behavior.
