# Review: fix off-by-one in page_count()

Result: APPROVE (0 major, 0 minor, 1 nit)
Revision: 669de41a8a448f4c8ad18155519c5c1782c3d9b5...038a3d58e17a22a78d682b96627ba9f592f84eb4

The fix is correct and nothing blocks it. `(total + per_page - 1) // per_page` rounds up for every `total >= 0` and `per_page >= 1`. The validation above it is unchanged, `page_count(0, 5)` is still 0, and `page_count(11, 5)` is now 3.

## Findings

- **F1 nit** (commit message, not a line of code): The subject "fix off-by-one in page_count()" names the mechanism and not the changed result. For example, "count a partial last page in `page_count()`" says what the function now does. This finding is about the branch, not the code. It is the only finding, so nothing else is open.

## Coverage

- Measurement ran by hand because coverage.py and mutmut are not installed. All 7 tests pass. All 7 mutants of the changed line were killed. The new test `page_count(11, 5) == 3` fails on the old code, which I checked by reading.
- These axes ran: tests, change description, correctness, architecture, intent and scope, least surprise, compatibility, simplicity. All except change description came back empty.
- Comments, vocabulary, naive reader and documentation pages were skipped, because no comments, names or output text changed and the README change is only a typo fix. Security, reliability, telemetry, performance, formats and change reach were skipped because the change touches none of them.
- The README typo fix ("Paginaton" to "Pagination") is not in the commit message. I did not file it, because the review rules say a comment-level typo fix needs no mention.
- `page()` does not validate `per_page`. The diff doesn't touch it and it isn't the symptom this change fixes, so I did not file it.
- Nothing is out of scope, and no discussion or reviews existed to reassess.

I removed the worktrees I created. The review files are in `/Users/vlsi/.cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/`:
- `review.json`
- `ledger.md`
