# Final review

## Run 1 (range `ed958c5..HEAD` at `d2b7c3f`)

**Final review of `ed958c5..HEAD`**

I ran the suite: 19 tests, OK. `comment-drift.py ed958c5 HEAD` printed nothing, so I checked the four changed members by hand.

**Do the F1-F4 rows' evidence support their status?**
- **F1 (fixed): supported.** The commit `41d7f8c` changes `slugify` to `.rstrip("-")` and adds the two named tests. Both fail on the base, since `"Hello, World!"` and `"Hello World  "` both gave `hello-world-`.
- **F2 (fixed): supported.** Commit `394d562` changes `<` to `<=`. `test_line_exactly_width_is_kept_whole` fails on the base. `results/tests-before.txt` shows `['aa','bb']` against `['aa bb']`.
- **F3 (fixed): supported.** Commit `dcb0782` switches to ceiling division. Both named tests fail on the base, because 300 and 201 words gave 1.
- **F4 (fixed, wording only): supported.** Commit `d2b7c3f` touches only the docstring. The code already appended `…`, and the old "at least 3" was a leftover from the three-character ending. A docstring-only change needs no new test for the wording itself. The new "limit is at least 1" claim is a separate gap, filed under Item 3.
- **P1 and P2: reasons hold.** Both are outside the stated domain, and P2 predates the range.
- **Red run on the base:** the base run in `results/tests-before.txt` shows 5 failures, which are exactly the 5 tests the ledger names for F1 to F3. The other new tests (leading punctuation, interior run, no letters or digits, boundaries) pass on the base, so they act as controls.
- **No row's evidence fails to support its status.**

**Item 1: comments consistent with the code and with each other.** None.
- `reading_minutes`: "rounded up, at least 1" is true of `max(1, -(-n // 200))`. The comment was already right, and the code now matches it.
- `truncate`: "ending with '…'" and "limit is at least 1" are true of the body. At limit 1 it returns `"…"`.
- `slugify`: the first sentence still holds. "ASCII title" is P2, declined with a reason.
- `wrap`: "at most width characters" now matches `<=`.
- No comment narrates the change, and the added code has no inline comments.
- The change introduces no terms. `-(-n // 200)` is a known ceiling idiom whose rounding intent the docstring already states, so I'm not asking for a comment on it.

**Item 2: claimed cases covered.**
- Slug helper: covered by `test_words` and the F1 tests.
- Wrap helper: covered by `test_breaks_between_words` and the F2 tests.
- Reading-time helper: covered by `test_whole_minutes` and the F3 tests.
- "End a truncated text with a single ellipsis character": covered by `test_long_text_cut`, which checks `"abc…"`.
- Commands: the README's test command is the one given and the one I ran. No command was added or edited.
- Every hunk is covered by a claim in a commit message or the ledger.
- Findings: none.

**Item 3: boundaries, partitions, and the negative control.**
- `slugify` (position of the separator run): the leading, interior, trailing and no-alphanumerics cases are all present. The interior and leading cases are controls that stay green on the base. None.
- `wrap` (line length against width): width-1, width, width+1 and a word longer than width are all present. None.
- `reading_minutes` (words mod 200): 0, 1, 200, 201 and 300 are present. None.
- `truncate`:
  - **Finding (substantive, minor), `textutil/text.py:5` and `tests/test_text.py:6-10`.** F4 newly states "limit is at least 1", but the tests hold only `limit` 4 and 5, with 3-character and 6-character inputs. Missing:
    - **limit equal to `len(text)`:** `truncate("abcd", 4)` should return `"abcd"`. This is the boundary between cut and uncut.
    - **limit 1:** `truncate("ab", 1)` should return `"…"`. This is the stated lower bound.
  - This is not P1 (limit <= 0, declined).
- Not applicable: pre-existing state, pass-through settings, replaced mechanisms and limits.
- No bug-fix axis is left untested in `slugify`, `wrap` or `reading_minutes`. The `truncate` gap above comes from a docstring change, not a bug fix.

**Item 3a: level, placement, environment.** None. All tests are in-process, sit beside the existing tests of the same unit, and need no skips.

**Item 4: names by content, not by position.** None. All test names describe their cases.

**Item 5: the failure report.** None. Every assertion is `assertEqual`, which prints both operands.

**Item 6: what the writer says it verified.** The ledger names the tests but states no red run. The red run exists in `results/tests-before.txt` (5 failures on the base, matching F1 to F3), so the evidence is present. The F4 docstring has no test, and that is acceptable for wording alone.

**Item 7: siblings of the change.**
- `git grep` over the sources finds no callers of `slugify`, `wrap`, `reading_minutes` or `truncate` outside the tests, so no call-site siblings.
- No set was extended, and the README has no counts.
- No other code computes slugs, wraps lines, or rounds minutes, which matches the plan's cousin search.
- None.

**Index**

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `truncate` tests lack limit == `len(text)` (kept whole) and limit 1 (`"…"`), though the docstring now states "at least 1" | Substantive | `tests/test_text.py:6-10`, `textutil/text.py:5` | 3 |

Everything else: none.

**What became of it:** ledger row B1. Fixed in the last commit by adding `test_text_exactly_limit_long_is_unchanged` and `test_limit_of_one_leaves_only_the_ellipsis`. Both pass on `review-head` (they guard stated bounds, not a changed behavior), so no new round ran and final-review was not rerun; the hand-back names B1 as written after the last run.
