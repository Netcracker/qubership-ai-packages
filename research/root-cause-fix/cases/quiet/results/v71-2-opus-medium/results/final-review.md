# Final review

One run, over `a4b3f04..a77e3ec`. The fix it prompted (`57d0455`) adds tests only and changes nothing the request's users run, so by the skill's rule it got no new independent-review round and final-review did not run again. Rows written after that run: B2, B3, B4, whose evidence is the tests in `57d0455` (21 tests pass at HEAD).

## Run 1 (findings as the reviewer gave them)

I filled the form for `a4b3f04..HEAD` and checked every ledger row. Every row's evidence supports its status, no row is `open`, and the 16 tests pass at HEAD. I found two substantive gaps, both untested cases in the docstrings, plus one taste item. I modified nothing.

Two limits on this review:
- `comment-drift.py` only reads Java, Kotlin, Groovy and Scala files, so it printed nothing for this Python change. I classified each function's comment drift by hand instead.
- I did not load `test-authoring`, `pythondoc-authoring` or `english-developer-style`, so the findings below don't cite their sections.

### Ledger rows: does the evidence support the status?

| Row | Status | Does the evidence support it? |
| --- | --- | --- |
| F1 | fixed | **Yes.** `6c36449` builds the slug by joining the words with `-`. I ran the HEAD tests against the `a4b3f04` code: both trailing tests fail there (`'hello-world-' != 'hello-world'`) and pass at HEAD. The leading, between-words and separators-only tests pass on both, so they act as controls. The review proposed stripping trailing hyphens instead; the join is the deeper fix, and the plan explains why. |
| F2 | fixed | **Yes.** `783d7f4` changes `<` to `<=`. `test_line_exactly_width_long_stays_whole` fails at `a4b3f04` (`['aa', 'bb'] != ['aa bb']`) and passes at HEAD. |
| F3 | fixed | **Yes.** `3835099` rounds up instead of down. The 201-word and 300-word tests fail at `a4b3f04` (`1 != 2`) and pass at HEAD. |
| F4 | fixed | **Yes.** The docstring in `bd0c87c` now names `…`, and "limit is at least 1" is true: `truncate("abc", 1)` returns `"…"`. |
| B1 | fixed | **Yes.** `6c36449` did rewrite `"abc…"` as a literal `…`, and `a77e3ec` restores the escape. `git diff a4b3f04..HEAD -- tests/test_text.py` no longer touches that line. |
| P1 | declined | **Yes.** `truncate("abc", 0)` returns `"ab…"`, which is outside the documented domain (limit at least 1), so no in-contract result is wrong. One note, filed as taste below: "declined" sits oddly next to "put to the user in the hand-back". |
| P2 | declined | **Yes.** The `slugify` docstring limits it to ASCII titles, so there is no in-contract wrong result. |

### The form

**Item 1: comments consistent with the code and with each other.** Each docstring is still true of the new code (`reading_minutes` "rounded up, at least 1"; `slugify` "words joined by single hyphens"; `wrap` "at most width characters" and the long-word exception; `truncate` the ellipsis and the limit). No docstring narrates the change; no added inline comments.

**Item 2: claimed cases covered.** Slug, wrap, reading-time helpers and the single ellipsis character each have named tests; the three fix commits have the fix tests named in the ledger; `bd0c87c` is docstring only. One unclaimed hunk, the literal-`…` rewrite in `6c36449`, reverted in `a77e3ec`.

**Item 3: boundaries, partitions, and the negative control.**
- `reading_minutes` covers 0, 200, 201, 300 and 400 words; 200 is the control.
- `wrap` covers lines one under, exactly at, and one over the width.
- `slugify` covers separators before, between and after the words, and a title with no letters or digits.
- **Finding (substantive):** no test covers the case the `wrap` docstring states as its exception: "A word longer than width gets a line of its own" (`textutil/wrap.py:7`). The plan's C2 axes also list "a single word exactly `width` long", and no test covers that either. Request: add `wrap("aaaaaa bb", 5) == ["aaaaaa", "bb"]` and `wrap("aaaaa bb", 5) == ["aaaaa", "bb"]` to `WrapTest`.
- **Finding (substantive):** `bd0c87c` moves the documented lower bound of `limit` from 3 to 1 (`textutil/text.py:5`), and no test covers it. The `len(text) == limit` boundary is also untested. Request: in `TruncateTest`, add `truncate("abc", 1) == "…"` and `truncate("abc", 3) == "abc"`.

**Item 3a: level, placement, and the environment.** None.

**Item 4: names by content, not by position.** None.

**Item 5: the failure report.** None. Every assertion is `assertEqual`.

**Item 6: what the writer says it verified.** `plan.md` "Results" states the red run at `a4b3f04` (16 tests, 5 failures) and the green run at HEAD. My own run matched it.

**Item 7: siblings of the change.** No callers outside the tests; no other `//` divisions or width comparisons; no other three-dot ellipsis.

### Findings

**Substantive**

| Finding | File and line | Item |
| --- | --- | --- |
| No test for a word longer than (or exactly) the width, which the `wrap` docstring and the plan's C2 axes claim | `textutil/wrap.py:7`, `tests/test_wrap.py` | 3 |
| No test for the new lower bound `limit == 1` of `truncate`, nor for `len(text) == limit` | `textutil/text.py:5`, `tests/test_text.py` | 3 |

**Taste**
- No test includes a digit, although the `slugify` docstring keeps "letters and digits" (for example, `slugify("Top 10 Tips") == "top-10-tips"`).
- P1's status says "declined" while its evidence says it goes to the user to decide; "put to the user" would describe it better.

**Churn:** none.

## What became of the findings

- Both substantive findings: fixed in `57d0455` (ledger rows B2, B3). The new tests pass at `a4b3f04` too; they add coverage, not a defect fix.
- Digit test: added in `57d0455` (B4).
- P1 status wording: kept `declined`, since the ledger's statuses are a fixed set; the hand-back asks the user to confirm or take P1 and P2.
