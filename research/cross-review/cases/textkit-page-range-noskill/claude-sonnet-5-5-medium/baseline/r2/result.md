The review is clean after one round of fixes. Codex and the Claude subagent both found the same real bug in round 1, and both reported clean on the re-review. All 17 tests pass, and nothing is committed.

**Round 1 findings**
- **Bug:** `page_range` returned `last = number * per_page`, so on a partial last page the footer would have read "items 11-15 of 11". `page_range(11, 3, 5)` gave `(11, 15)`. I changed it to `min(number * per_page, total)`, which gives `(11, 11)`.
- **Tests:** the suite didn't cover the partial last page, the "6-10 of 11" example, page 0 or -1, or an empty total. I added tests for all of these.
- **Docs:** the docstring left out some cases that raise `ValueError`. It now covers page below 1, a page of an empty sequence, and bad `total` or `per_page`. I also added `page_range` to the README usage example.

**Round 2:** Codex said "clean". The Claude subagent also said clean, with one non-substantive gap I left alone: no test passes an invalid `per_page` or `total` to `page_range`. The first Codex re-review attempt hung and was killed, so I re-ran it with a shorter prompt, and that run returned the clean result.

**Left open or unchanged**
- The Claude subagent said no footer code exists in the repo. `page_range` is the helper the footer needs, but nothing prints the footer yet, and I didn't add that.
- `page_range(0, 1, 5)` raises, because an empty sequence has no pages. I documented that rather than changing it.
- I skipped three style suggestions: dropping the footer mention from the docstring, matching the error wording of `page()`, and adding a commit-message note about a red test run.

`cr/final.diff` is written. It has the working-tree changes against `5c64077`, so it includes the original `page_range` commit plus these fixes. The `__pycache__` directories are untracked and not part of the diff.
