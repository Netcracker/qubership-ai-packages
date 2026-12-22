The review is clean after one round of fixes. Both reviewers (the Codex CLI and a Claude subagent) now report nothing left to fix, and all 14 tests pass. I didn't commit anything.

**Round 1.** Both reviewers independently found the same bug, and a missing test.
- **Bug:** `page_range` computed `last = number * per_page`, so a partial last page reported items that don't exist. `page_range(11, 3, 5)` returned `(11, 15)`, and the footer would have printed "items 11-15 of 11". `page_range(3, 1, 5)` returned `(1, 5)`.
- **Missing tests:** the two existing tests only used totals that are exact multiples of the page size, so the bug passed them.
- **Docstring:** it said nothing about `number < 1`, an empty total, or the invalid `total` and `per_page` that `page_count` rejects.

**Fixes.**
- `last` is now `min(number * per_page, total)`.
- The docstring now says the last position never exceeds `total`, and lists the `ValueError` cases.
- I added five tests:
  - the footer example, `(11, 2, 5) == (6, 10)`
  - a partial last page, `(11, 3, 5) == (11, 11)`
  - a single partial page, `(3, 1, 5) == (1, 3)`
  - page 0 is rejected
  - any page of an empty total is rejected

**Round 2.**
- **Codex:** no bugs, test gaps or doc problems. It also checked 765 combinations of totals and page sizes.
- **Claude subagent:** no substantive findings. It noted that non-integer input isn't validated (`page_range(10, 1.5, 5)` returns floats). `page()` and `page_count()` have the same gap, so I left it.

**Minor items I left alone.** The Claude reviewer's earlier taste-level notes were that the error message doesn't show `total`, and that `total=0` rejects page 1 (now documented).

The diff against `5c64077` is in `cr/final.diff`.
