The cross-review is finished with verdict **clean**. It found a real bug in `page_range` that is now fixed. Nothing is committed.

**The bug.** On a partial last page, `page_range` gave a last position past the end of the list. With 11 items at 5 per page, page 3 returned `(11, 15)`, so the footer would have printed "items 11-15 of 11". Both reviewers found it independently. It now returns `(11, 11)`.

**Rounds.** The run took 5 of the allowed 6 rounds; none was degraded.
- **Round 4 was stale.** Codex ran pytest inside the repository and left untracked `.pyc` files, which made the round's result untrustworthy. The source files hadn't changed.
- **Round 5** re-reviewed the same code with Codex set not to write bytecode. Both reviewers approved with nothing found, which is why the run stopped there.

**What was fixed** (each fix was checked by undoing it and watching its tests fail, re-confirmed after the loop stopped):
- **F-001 (blocker):** the last position is now capped at the item count (`last = min(number * per_page, total)` in `src/textkit/paginate.py`). New tests cover partial last pages, a full last page that must not be shortened, and a check of every page against what `page()` returns.
- **F-002 (major):** the task's footer example, `page_range(11, 2, 5) == (6, 10)`, is now a test. Before, only page 1 was tested.
- **F-003 (major):** rejection is now tested for page 0, a negative page, a page past a partial last page, and page 1 of an empty report. The docstring now says these are rejected.
- **F-004 (minor):** an invalid `per_page` or a negative `total` is now tested through `page_range` (it relies on `page_count` to reject them), and the docstring states it. I fixed it even though it didn't block, because you asked me to fix what the review finds.
- **Final review:** an independent final check of the whole change asked for two more edits: a clearer `Raises` sentence in the docstring, and a cross-check test that lists every wrong page instead of stopping at the first. These went through round 4/5 as above.

**Rejected:** nothing.

**Still open:** nothing blocking and no follow-ups. One minor suggestion I didn't act on: `test_page_range_rejects_page_past_the_end` could become one more row of the new rejection test. The reviewers also noted some things that predate this change, which I left alone. I can fix any of them if you want:
- The repository has no `.gitignore`, so `__pycache__` files show up as untracked.
- `page()` doesn't check `per_page`, unlike `page_count()`.
- Non-whole page numbers aren't rejected: `page_range(11, 2.5, 5)` returns `(8.5, 11)`.
- `README.md` misspells "Pagination" and its usage section doesn't mention `page_range`.

**Checks:** all 23 tests pass on the final code. The repository has no formatter, coverage or mutation tool configured, so none ran. The change is ready to commit.

Files are in `cr/`:
- report.md
- state.json
- checks.md
- final.diff
