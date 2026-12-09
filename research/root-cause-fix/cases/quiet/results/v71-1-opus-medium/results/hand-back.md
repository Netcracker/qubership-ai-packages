I fixed all four review findings in six local commits on `main`. Nothing was pushed, and no replies were posted. The full suite passes at HEAD: 11 tests. At the start, 5 tests ran and all passed.

**Your instructions:** fix every finding, nothing deferred, go ahead without waiting for approval, no push, no replies. No source was unreadable.

**What each fix does.** In each case the function is the only place that computes the property, so that function owns it.

- **C1, F1 (`slugify`):** a hyphen is written only when the next letter or digit arrives, so a slug never ends in one. `slugify("Hello, World!")` now returns `hello-world`.
- **C2, F2 and F8 (`wrap`):** a word joins the line when the result is at most `width` characters (`<=` instead of `<`). `wrap("aa bb", 5)` now returns `["aa bb"]`.
- **C3, F3 (`reading_minutes`):** the division rounds up and the result is still at least 1. A 300-word post now takes 2 minutes.
- **C4, F4 and F5 (`truncate` docstring):** it names `"…"` and a limit of at least 1. The code is unchanged.

**Commits:**
- `7363e4e` Keep a hyphen out of the end of a slug
- `ba0ede7` Keep a line as wide as the limit on one line in wrap
- `e26c78e` Round a partial minute up in reading_minutes
- `8f10de1` Name the single-character ellipsis in the truncate docstring
- `e154f03` Test truncate at the smallest limit its docstring allows
- `c8895b9` Test wrap on a word longer than the width and on empty text

**Checks:** I added none, so there is no `check-before.txt` or `check-after.txt`. Each class has one member, and the search found no other code computing slugs, line breaks, or reading time.

**Tests:** `python3 -m unittest discover -s tests -t .`. Run on `review-head`'s code, the new tests fail exactly on the reported inputs: "Hello, World!" and "Hello World..."; width 5; 201, 300, and 401 words. Their controls pass. All pass at HEAD.

**Ledger:**

| Row | Status | What it is |
| --- | --- | --- |
| F1–F4 | fixed | The review's findings. |
| F5 | fixed | A review proposal: the `truncate` docstring change also widens the accepted limit. I recorded it and added a test. |
| F6, F9 | answered | Non-ASCII letters in `slugify`: outside the docstring's ASCII domain, no change. |
| F7 | disputed | `truncate("hello", 0)` returns `hell…`. A limit of 0 is outside the documented domain, so nothing is required there. |
| F8 | fixed | Final-review: missing `wrap` tests. |

Nothing is excluded, declined, or deferred.

**Reviews:**
- **Independent review:** one round. It found no wrong results, and it confirmed each fix holds on every path and that each test fails without its fix. It made the F5 and F6 proposals. The only follow-up was a test, so there was no second round.
- **Final review:** one run. Its two substantive findings became F7 (disputed) and F8 (fixed in `c8895b9`, test-only, so no rerun). Its taste note became F9. Rows written after that run: F7, F8, F9.

**Decision for you:** should `truncate` raise `ValueError` for a limit below 1, rather than leaving it undefined? I'd keep the documented precondition, since the task statement doesn't ask for a guard.

Everything is in `results/`: `fix.diff`, `plan.md`, `address-ledger.md`, `tests-before.txt`, `tests-after.txt`, `independent-review.md`, `final-review.md`, and this file.
