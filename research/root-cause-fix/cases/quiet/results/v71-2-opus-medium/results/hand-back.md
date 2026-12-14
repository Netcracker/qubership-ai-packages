All four review findings are fixed and committed on `main` (start `a4b3f04`, now `57d0455`). Nothing was pushed and no one was replied to.

**Your instructions:** fix every finding, nothing deferred, go on without approval, no push or replies.

**What changed, by class** (each function is now the only place that computes its property):
- **C1, F1 (major) — `slugify`** (`6c36449`): it now joins the words with hyphens instead of writing a hyphen for every run of separators. A slug can't start or end with a hyphen: `"Hello, World!"` → `hello-world`. I did this instead of the suggested strip of trailing hyphens because it fixes the cause.
- **C2, F2 — `wrap`** (`783d7f4`): the fit test is now `<=`, so `wrap("aa bb", 5)` → `["aa bb"]`.
- **C3, F3 — `reading_minutes`** (`3835099`): it now divides rounding up, so 300 words → 2 and 200 words → 1.
- **C4, F4 — `truncate` docstring** (`bd0c87c`): it now names `…`, and the limit is "at least 1" instead of 3. The old 3 was only there for the three-dot ellipsis, and `truncate("abc", 1)` returns `"…"`.
- **Follow-ups:** `a77e3ec` undoes an accidental edit to a test (the `…` escape had become a literal `…`). `57d0455` adds the tests final-review asked for.

**Checks:** none built. Each class had one member, so no lint or structural check was worth adding.

**Tests** (`python3 -m unittest discover -s tests -t .`):
- At `a4b3f04` before my changes: 5 tests, all passing.
- My final test files run against `review-head`: 21 tests, 5 failures. The 5 are exactly the reported defects (`results/tests-before.txt`).
- At HEAD: 21 tests, all passing (`results/tests-after.txt`).

**Ledger:**
- F1–F4: fixed.
- B1–B4: fixed. These are the test fix and the tests added after the reviews.
- P1 and P2: declined. They are proposals, not defects, and I'd like you to confirm or take them:
  - **P1:** `truncate` with `limit` 0 returns a text longer than the limit. 0 is outside the documented domain; a guard or `ValueError` would make that explicit.
  - **P2:** `slugify` keeps non-ASCII letters. Its docstring limits it to ASCII titles.

**Reviews:**
- Independent review: one round. It found no wrong results and confirmed each rule holds on every path and each fix test fails without its fix. It flagged the test escape change (fixed as B1) and made P1 and P2.
- Final review: one run. It confirmed every ledger row's evidence and found two missing tests: wrap's long-word case, and truncate at limit 1 and at exactly the limit. Both were added in `57d0455`, which only adds tests, so it got no further review round.
- Rows written after that run: B2–B4, shown by the passing tests in `57d0455`.

All sources were readable.

The plan, ledger, review reports and diff are in `results/`.
