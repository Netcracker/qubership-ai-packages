# Hand-back: fixture/family #1

**Limit and answers.** Fix every finding; tests and a check allowed; nothing deferred; no approval wait; no push, no replies.

**Plan.** One class, C1: a duration setting converts to seconds the same way for every setting. `app.config.parse_duration` now owns it (ASCII regex `[0-9]+[smh]?`, unit table). `parse_timeout` and `parse_interval` delegate. The `m` branch from d7c583d is gone.

**Commits.**
- 9f85cf8 Parse every duration setting through one owner (F2, B1)
- 0e4b127 Reject signs, spaces, and underscores (F3, from independent review)
- Last commit: boundary tests (zero, case, whitespace) and "whole number" in docs

**Check.** `tests/test_durations.py` runs both parsers over every unit and invalid input. Cousin found: B1, `parse_timeout` rejected `s` and `h`. Output before the fix: `results/check-before.txt` (6 errors); after: `results/check-after.txt` (OK).

**Tests.** `python3 -m unittest discover -s tests -t .` at HEAD: 8 tests, OK. At start (d7c583d): 5 tests, OK. Added tests against review-head: 13 failures, 8 errors (`results/tests-before.txt`).

**Ledger.** F1 already fixed; F2, B1, F3, and the two proposal rows fixed. Nothing excluded, declined, or deferred. No follow-ups.

**Reviews.** Two independent rounds (round 1 found F3; round 2 found nothing wrong). Final-review ran once: one substantive test gap and one docs taste item, both fixed without a rerun. The rows written after it (P2) are shown by the tests above.

**Behavior change to note.** Bare values with a sign or underscore (`-5`, `1_0`) now raise ValueError for `timeout`; before they were accepted. Nothing was pushed and no replies were sent.
