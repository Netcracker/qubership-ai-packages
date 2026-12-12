# Independent review

Reviewer: a fresh general-purpose subagent (cross-review is not installed), given the diff against `review-base`, the
task statement, and the ledger. One round: its only finding was fixed with a docstring change, which changes no
behavior, so no second round ran.

## Round 1, as the reviewer gave it

I found no major or minor defects. The tests pass (10 tests).

**1. Findings**

- **Nit, `textutil/text.py:12` (`slugify` docstring).** The docstring says words are "joined by single hyphens", but the code splits at every character that is not a letter or digit, including an apostrophe inside a word. For example, `slugify("Don't stop")` returns `"don-t-stop"`. The fix is either to say the slug splits at every non-alphanumeric character or to drop apostrophes before splitting. Whether `don-t` is acceptable is a product choice, not a crash.
- **Not a defect.** `truncate("abc", 0)` returns `"ab…"`, which is longer than the limit. The docstring now says the limit must be at least 1, so this input is outside the contract and the code agrees with the doc.

I found no other correctness defects or doc mismatches in `stats.py`, `wrap.py`, `truncate`, or the tests. `wrap("", 3)` returns `[]`, and a word longer than the width gets its own line as the docstring says.

**2. Ledger rows marked fixed** (each judged against `git diff HEAD`, which is the fix itself)

- **F1 (slugify trailing hyphen): fixes the cause.** The old code added a hyphen as soon as it saw a separator, before knowing whether a letter or digit would follow. That is why a title ending in punctuation got a trailing hyphen. The new code only records that it saw a separator and writes the hyphen when the next letter or digit arrives, and only if output already exists. That rules out leading, trailing, and doubled hyphens by construction, not just the reported case. The test covers trailing punctuation, leading punctuation, runs of separators, and titles made only of punctuation.
- **F2 (wrap breaks an exactly-full line): fixes the cause.** The comparison was off by one (`<` changed to `<=`). This line is the only place the width limit is checked. Tests cover a line one shorter than the width, exactly the width, and one longer.
- **F3 (reading time rounds down): fixes the cause.** `(n + 199) // 200` is ceiling division, and `max(1, …)` keeps the minimum of 1. The word count is computed in this one place. Tests cover 0, 1, 199, 200, 201, 300 and 400 words.
- **F4 (docstring still says "..."): fixed.** The docstring now says "…", which matches the `"…"` the code appends. Nothing else in `textutil/` or `README.md` mentions "...".
- **B1 (docstring still says the limit is at least 3): fixed.** The docstring now says "at least 1". That matches `text[: limit - 1] + "…"`: `truncate("abc", 1)` returns `"…"`. No other text in the repo states the old limit.

## Disposition

- `slugify` docstring nit: ledger row F5, class C5, fixed in `textutil/text.py:12` (the docstring now says "runs of
  letters and digits").
- `truncate("abc", 0)`: the reviewer judged it not a defect; no action.
