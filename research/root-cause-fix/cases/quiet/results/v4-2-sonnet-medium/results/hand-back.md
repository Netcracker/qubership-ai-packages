# Hand-back: request 1 (local, fixture/quiet)

**Your limit and answers.** None: fix every finding, tests and rules allowed, nothing deferred, no waiting for approval, no push, no replies. No question was needed.

**Plan as carried out.** Four classes, one member each, so no check was built (one wrong decision in one function each, no cousins found):
- C1, F1: `slugify` strips the trailing hyphen. `abde965`.
- C2, F2: `wrap` compares with `<=`. `12c6d05`.
- C3, F3: `reading_minutes` rounds up. `e426811`.
- C4, F4 (wording only): the `truncate` docstring names the ellipsis character. `0cfe57a`.
- `2f33f19`: after final-review, the round-up is written `(words + 199) // 200` (same results for 0..4999 words), the docstring names U+2026, and `truncate` has tests at `len == limit` and `limit == 3`.

Each function owns its property: `slugify`, `wrap`, `reading_minutes`.

**Tests.** `python3 -m unittest discover -s tests -t .` at HEAD: 18 tests, OK. At `start` (34a34ba) the old tests passed (5). The new and changed tests on `review-head`: 4 fail, exactly the reported defects (trailing slug hyphen, width-exact line, 300 and 201 words); the boundary tests pass there as controls (results/tests-before.txt).

**Ledger.** F1 to F4 fixed; R1 to R3 (final-review) fixed; R4 answered. Nothing excluded, declined, or deferred, so no follow-up text to file. No source was unreadable (review.json only; no threads).

**Independent review.** One round, no findings. **Final-review.** One run: three substantive findings and one taste finding, all taken in `2f33f19`, none behavior-changing, so no rerun.

**Note.** I first committed three tests-only commits by mistake (a failed `sed`), then reset them before any review and redid them; the history shows only the final commits. Nothing was pushed or posted. Files are in results/.
