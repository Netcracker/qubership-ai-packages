# Hand-back: request 1 (local, fixture/quiet)

**Limit and answers.** No limit. Fix every finding; tests allowed; nothing deferred; no approval wait; no push, no replies. No questions were needed.

**Plan as carried out** (`results/plan.md`). All four classes had one member, no cousins in `textutil/`, and no check was built. The owner of each property is the one function that computes it:
- C1 `slugify` (F1): a hyphen is emitted only before the next letter or digit, so none lands at either end.
- C2 `wrap` (F2): `<` became `<=`, so a line exactly `width` long stays whole.
- C3 `reading_minutes` (F3): ceiling division, at least 1.
- C4 `truncate` docstring (F4): names the single "…" and the limit of at least 1 (was 3, a leftover of "...").

**Commits.** `6d4c4d1` slugify, `d6dccca` wrap, `c78d83a` reading_minutes, `ad9cebe` docstring, plus a last commit with the truncate boundary tests and a split slug test.

**Tests.** `python3 -m unittest discover -s tests -t .`: 17 tests OK at HEAD, and the suite was green at `2510753`, so nothing failed at start. The tests added or changed, run against `review-head` code, give 5 failures (the reported inputs of F1, F2, F3): `results/tests-before.txt`. After: `results/tests-after.txt`.

**Ledger** (`results/address-ledger.md`): F1-F4 all `fixed`. No excluded, declined, or deferred row; nothing to file. All sources readable (review.json only; no threads).

**Independent review.** One round, no substantive findings. Its remark that `truncate` had no test was partly wrong (`test_long_text_cut` existed), but its point about the boundaries stood and was covered below.

**Final review.** One run: one substantive finding (the "limit is at least 1" claim was untested) and one taste finding (two assertions in one test). Both taken in the last commit, which changes tests only, so I did not rerun the review.

**Not done.** Nothing pushed or replied. The `slugify` docstring still says "ASCII title" while `isalnum` accepts non-ASCII letters; it predates this change, so I left it.
