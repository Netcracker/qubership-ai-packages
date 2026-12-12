I fixed all four review findings plus the gaps the two follow-up reviews found. The suite passes: 12 tests. Nothing was pushed and no replies were sent.

**Your instructions:** fix every finding, defer nothing, and go ahead without waiting for approval. Nobody was asked a question about intent, because none was open.

**What changed.** Each class has one function that owns its rule, and the fix is in that function:
- **C1, slug (F1, major):** `slugify` now strips trailing hyphens (`textutil/text.py:23`). "Hello, World!" gives `hello-world`.
- **C2, wrap (F2):** `wrap` compares with `<=`, so a line exactly `width` characters long is no longer broken (`textutil/wrap.py:11`).
- **C3, reading time (F3):** `reading_minutes` rounds up with ceiling division (`textutil/stats.py:6`). 300 words give 2 minutes.
- **C4, docstring (F4, plus B1 that the search turned up):** the `truncate` docstring now names "…" (U+2026). It also says the limit is at least 1; "at least 3" was the length of the old "...".

**Checks:** none were built. Each class had one member and no history of earlier fixes, so the tests are the regression net. The search found one more stale spot, B1, and no other code that computes these values.

**Tests.** Each class has its edge cases as separate subtests:
- slug: runs of other characters at the start, middle, and end, one or several long, plus "!!!" and the empty title;
- wrap: widths 4, 5, and 6 around a 5-character line, a word longer than the width, and empty text;
- reading time: 0, 1, 199, 200, 201, 300, and 400 words;
- truncate: a text exactly `limit` long, and a limit of 1.

Run on the `review-head` code, the reported inputs fail (5 subtests) and the comparison cases pass (`results/tests-before.txt`).

**Ledger** (in `results/address-ledger.md`):

| Id | Status |
| --- | --- |
| F1–F4, B1 | fixed |
| R1 (missing test: text exactly `limit` long) | fixed |
| R2 (`truncate` with limit 0) | disputed: outside the documented precondition "limit is at least 1" |
| R3 (non-ASCII title passed to `slugify`) | disputed: the docstring limits input to an ASCII title |
| S1 (vague "words" in the slugify docstring), S2 and S3 (missing slug and wrap edge cases) | fixed |

No finding was deferred or excluded.

**Independent review:** 2 rounds, each by a fresh subagent. Round 1 raised R1–R3. Round 2 had no findings.

**Final review:** 2 runs. Run 1 raised S1–S3 as substantive. Run 2 had no findings, and it confirmed that each ledger row is fixed or disputed with evidence. It also confirmed that each class is decided only in its own function and that the tests cover each class's edge cases.

**Commits on `main`** after `review-head`:
- b861d8e: the fixes
- eb72345: the R1 test
- a727899: the S1–S3 fixes
