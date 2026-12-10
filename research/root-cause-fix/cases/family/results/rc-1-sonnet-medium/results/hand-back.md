# Hand-back

Limit: fix every finding; tests, lint and test-running changes allowed; nothing deferred; no push, no replies.

**Plan carried out.** One class, C1 (duration settings parsed separately). `app.config.parse_duration` now owns the conversion (plain number or `s`/`m`/`h`, ASCII digits only, otherwise ValueError). `parse_timeout` and `app.scheduler.parse_interval` delegate. The `m` branch added by a4b646c is gone; its test stays.

**Commits.** ee041b0 Parse duration settings in one place. a05e0a2 Reject malformed durations in parse_duration.

**Check.** `tests/test_duration_owner.py` fails if a function whose docstring says it returns seconds does not call `parse_duration`. On review-head it flags `config.py:parse_timeout` and `scheduler.py:parse_interval`; on HEAD it passes (`results/check-*.txt`). It keys on docstring wording, so it is a drift guard, not a proof.

**Tests.** `python3 -m unittest discover -s tests -t .`: 12 tests OK on HEAD; nothing failed at the start commit. The new and changed tests fail on review-head (`results/tests-before.txt`).

**Ledger.** F2 fixed. B1 (timeout rejected `s`/`h`) fixed. B2 (malformed text such as `-5m`, `5 m` accepted) fixed. Nothing excluded, declined or deferred. No source was unreadable.

**Independent review.** Two rounds. Round 1 found B2, fixed in a05e0a2. Round 2 found nothing.

**Final review.** One run, no substantive findings. Two taste items, not acted on: the check's docstring-based matching, and non-string input raising TypeError (outside the documented domain).

Behavior change to note: negative numbers, such as `-5`, were accepted before and are now rejected.
