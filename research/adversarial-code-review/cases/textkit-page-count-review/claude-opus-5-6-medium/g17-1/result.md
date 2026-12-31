# Review: fix off-by-one in page_count()

Result: APPROVE (0 major, 0 minor, 0 nit)
Revision: `669de41a8a448f4c8ad18155519c5c1782c3d9b5...038a3d58e17a22a78d682b96627ba9f592f84eb4`

There are no findings.

- **Fix:** `page_count(11, 5)` now returns 3, as the commit message says. For every total from 0 to 200 and page size from 1 to 210, the counted pages from `page()` hold each item exactly once, and none is empty.
- **Tests:** the new test fails on the base code and passes at the head, and so do the other six tests at the head. `pytest` isn't installed here, so they ran under a small stand-in, and the real `pytest` setup in `pyproject.toml` wasn't exercised. No coverage or mutation tool was available either.
- **Outside this repository:** the README says a report renderer uses these helpers, but its code isn't here. If it adds 1 to make up for the old rounding, it will now show one page too many.

The temporary clone and worktrees are removed, and your checkout is unchanged.

Files:
- `/var/tmp/eval-247/tmp/tmp.OSODcOtf2G/cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/review.json`
- `/var/tmp/eval-247/tmp/tmp.OSODcOtf2G/cache/adversarial-code-review/local-repo-038a3d58/round-1-038a3d58/ledger.md`
