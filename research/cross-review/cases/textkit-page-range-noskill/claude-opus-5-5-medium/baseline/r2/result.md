The review is clean. After three rounds, Codex and the Claude reviewer both report no substantive findings, and all 16 tests pass with `python3 -m pytest -q`. The fixes are in the working tree and not committed, as you asked.

**Round 1: both reviewers found a real bug.** On a partly filled last page, `page_range()` reported a last position beyond the item count. `page_range(11, 3, 5)` returned `(11, 15)`, so the footer would print "items 11-15 of 11". The tests missed it because they only covered page 1 and one page past the end. I fixed it:
- **Bug:** the last position is now capped at the total, so that call returns `(11, 11)`.
- **Tests:** I added the "6-10 of 11" page, the partly filled last page, a full last page, page 0, and a total of 0. The partly-filled-page test fails on the original code and passes now.
- **Error messages:** page 0 now gets the same message as `page()`. A page past the end now gets "number must be at most 2, the page count for 10 items, got 3".
- **Docstring:** it now lists every case that raises `ValueError`.
- **README:** I added a `page_range` usage line and fixed the existing "Paginaton" typo.

**Round 2:** Codex reported no findings, after checking `page_range` against `page()` for every total up to 100. The Claude reviewer raised only minor points, which I applied: clearer docstring wording, more informative error messages, two tests for errors passed through from `page_count`, a more accurate test name, and a README note that `page_range` raises past the last page.

**Round 3:** neither reviewer found anything substantive. I took one more wording fix for the docstring and left these as they are:
- **Total of 0:** the function rejects every page, which is how I read "reject a page past the end", since there are no pages. A footer for an empty report can't call it, so the report code has to handle that case itself.
- **Negative page numbers:** I didn't add a test for them because they hit the same check as page 0.
- **Non-integer page numbers:** these aren't rejected, which matches `page()`.
- **Last page with one item:** it comes back as `(11, 11)`. If you want "item 11 of 11" instead of "items 11-11 of 11", the footer has to format it that way.

The final diff against `5c64077` is in `cr/final.diff`. Running pytest also left `__pycache__/` folders, which aren't ignored, in `src/textkit/` and `tests/`.
