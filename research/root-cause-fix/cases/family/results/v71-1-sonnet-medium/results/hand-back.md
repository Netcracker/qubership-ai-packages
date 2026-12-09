# Hand-back: request 1 (fixture/family, local)

**Limit and answers.** Fix every finding; tests and checks may be added; nothing deferred; no push, no replies.

**Plan.** One class, C1: a duration setting becomes seconds. `app/duration.py:parse_duration` now owns the conversion: a whole number, optionally followed by `s`, `m`, or `h`. Anything else raises `ValueError`. `config.parse_timeout` and `scheduler.parse_interval` delegate to it. The `m` branch from the earlier F1 fix is now part of the general computation, and its test stays.

**Commit.** `7996f3c` Parse every duration setting through one owner.

**Check.** `tests/test_duration_settings.py` runs every parser in `DURATION_PARSERS` over the same valid and invalid values. Before the fix: 1 failure and 7 errors (`results/check-before.txt`). After: OK (`results/check-after.txt`). A new duration parser goes into that list.

**Tests.** `python3 -m unittest discover -s tests -t .`: 7 tests OK at HEAD. Nothing failed at the start commit.

**Ledger.**
- F2 (major): fixed. `parse_interval("2h")` returns 7200.
- B1 (cousin of F2): fixed. `parse_timeout` rejected `s` and `h` as well.

**Behavior change to confirm.** The old `int()` accepted `" 5"`, `"-5"`, `"1_0"`, and non-ASCII digits, and `"5 m"` passed through `int("5 ")`. These now raise `ValueError`, because the docs promise only a number with an optional suffix. The commit message does not name this narrowing. A non-string value now raises `TypeError`. I took neither reviewer proposal (explicit `ValueError` for non-strings, extra test cases): they are outside the documented domain. Say if you want them.

**Reviews.** The independent review took one round and found no wrong result. The final review ran once and found nothing. Neither made a fix necessary.

**Sources.** `review/review.json` only; there were no threads.
