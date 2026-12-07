# Hand-back

Limit: none; fix every finding. Intent questions: none open.

**Plan.** One class, C1 (family FAM1, recurring): every duration setting is converted to seconds by one parser. `app.config.parse_duration` now owns it (`removes_cause`). `parse_timeout` and `scheduler.parse_interval` delegate to it. The `m` branch from the earlier fix is now a row of the unit table, and its test stays.

**Ledger.**
- F2 fixed: `retry_interval` accepts `s`, `m`, `h`.
- B1, cousin of F2, fixed: `timeout` now accepts `s` and `h`, not only `m`.
- B2, found by independent review, fixed: only ASCII digits are accepted.
- B3, found by final-review, fixed: `docs/settings.md` now says whole numbers and lists rejected forms.
Nothing deferred, excluded, or disputed.

**Check.** `tests/test_durations.py` runs both parsers over the same valid and invalid inputs. It is part of `python3 -m unittest discover -s tests -t .`. On the unfixed code it fails (1 failure, 5 errors; `results/check-before.txt`). On the fixed code it passes (`results/check-after.txt`). `results/tests-before.txt` is the run against `review-head`.

**Reviews.** Independent review: fresh subagent, 3 rounds (one finding, fixed). Round 2 ran on a tree where a failed `sed` had left the round-1 fix unapplied, so round 3 re-reviewed the fixed tree. Final-review: one run, one substantive finding (docs), fixed. Remaining taste items were not acted on: duplicate older tests, untested uppercase/whitespace forms, and the stale `proposed_solution` in `review.json`.

Committed locally; not pushed, no replies posted.
