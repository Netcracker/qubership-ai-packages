# Hand-back, request local://fixture/quiet/1

All four findings are fixed and committed on `main`. Nothing was pushed or replied to.

**Limit and answers.** No limit. You said to fix every finding, allowed a lint rule, a test, or a change to how the tests run, deferred nothing, and told me to go on without approval. No question went to you.

**Plan as carried out.** Each finding is a class of one. Each fix sits in the one function that computes the property, so no check was built (no class has two or more members).

| Class | Rule | Owner now |
| --- | --- | --- |
| C1 | A slug's hyphens all sit between letters or digits. | `slugify` strips trailing hyphens |
| C2 | A line stays whole when it is at most `width` long. | `wrap` compares with `<=` |
| C3 | `reading_minutes` is the ceiling of words/200, at least 1. | `reading_minutes` |
| C4 | The `truncate` docstring states what the code appends (wording only). | `truncate` docstring |

**Commits** (`review-head..HEAD`):
- `41d7f8c` Strip the trailing hyphen from a slug (F1)
- `394d562` Keep a line exactly as wide as the limit whole in wrap (F2)
- `dcb0782` Round a partial minute up in reading_minutes (F3)
- `d2b7c3f` Name the ellipsis character in the truncate docstring (F4). It also changes "limit is at least 3" to "at least 1", which the single-character ending makes true.
- `dad3b0a` Test truncate at its limit and at a limit of 1 (B1)

**Tests.** `python3 -m unittest discover -s tests -t .` at HEAD: 21 tests, OK. At `review-head`, the tests I added or changed fail 5 of 21, exactly the F1 to F3 tests; the others pass there as controls. At `review-head` the original suite also passed, so nothing failed at the start.

**Ledger** (`results/address-ledger.md`):
- F1, F2, F3, F4: fixed, with the commits and tests above.
- B1: fixed. `final-review` found that the bounds the docstring states for `truncate` (text exactly as long as the limit, limit 1) had no test.
- P1, declined: `truncate` with a limit of 0 or less could raise `ValueError`. The input is outside the documented domain.
- P2, declined: the `slugify` docstring says "ASCII title", but non-ASCII letters pass through `isalnum()`. This predates the change and is outside the stated domain.

No excluded findings. Nothing to file as follow-up. All sources could be read; there were no review threads.

**Reviews.**
- Independent review: one round, over `ed958c5..HEAD` at `d2b7c3f`. It found no wrong results and two proposals, P1 and P2, which I declined. No fix followed, so no second round.
- Final-review: one run, over the same range. It found one substantive item (B1), fixed in `dad3b0a`. B1 is a row written after final-review's last run. Its evidence is the two new tests, which pass at HEAD. They pass at `review-head` too, because they guard bounds and not a changed behavior. final-review was not rerun.

**Files.** The plan, ledger, diffs, test outputs, and review findings are in `results/`. That directory is not committed, so `git diff review-head HEAD` stays what `results/fix.diff` holds. No check was built, so there are no `check-before.txt` or `check-after.txt`.

One note on process: I first committed the slug fix inside the wrong commit because a `sed` call failed. I caught it before any review and rebuilt my own local commits, so the history above is correct.
