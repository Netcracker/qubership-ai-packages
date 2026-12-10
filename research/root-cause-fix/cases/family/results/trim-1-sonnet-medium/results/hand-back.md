# Hand-back: request 1 (local, fixture/family)

Limit and answers: none. You said to fix every finding, allowed a test or a check, deferred nothing, and told me not to push or reply.

**Fixed.** `retry_interval` now accepts `s`, `m`, and `h`, and so does `timeout`. `parse_timeout("30s")` and `parse_timeout("2h")` also failed, which the review had not listed (B1).

**Plan (class C1).** All duration settings convert to seconds by one rule. `app.config.parse_duration` now owns the unit table. `parse_timeout` and `parse_interval` delegate to it. This replaces the `m` branch that the fix for F1 had added to `parse_timeout`. A source check was not needed. `tests/test_durations.py` runs both parsers over every documented form, and it is the check.

**Commit.** `cc12033` Parse every duration setting through one function.

**Tests.** `python3 -m unittest discover -s tests -t .` gives 8 tests OK at HEAD. Nothing failed at the start commit. The new tests give 6 errors on `review-head` (`results/tests-before.txt`). The unknown-suffix and bare-suffix cases pass before and after, as the boundary control.

**Ledger.** F2 and B1 are fixed. Two proposals from the independent review are declined: reject negative durations, and reject odd `int()` spellings such as `1_0s` or `5 m`. Neither is a wrong result on an input the task accepts, and the previous head accepted them too. If you want them, say so. Nothing is deferred, excluded, or unreadable.

**Reviews.** The independent review took 1 round over `9bd3cac..cc12033` and found no wrong results. `final-review` ran once and found nothing substantive. No fix followed either review, so no row was written after the last `final-review` run.

Files are in `results/`. I did not push or reply to anyone.
