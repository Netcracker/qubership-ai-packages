# Independent review

One round, over `a4b3f04..bd0c87c`. The fix it prompted (`a77e3ec`) restores a test literal and changes nothing the request delivers to its users, so it got no second round.

## Round 1 (reviewer's findings as given)

I found no wrong results that the four commits introduce, and none left in the classes they fix. All 16 tests pass at HEAD.

**1. Wrong results**
- None. I checked these inputs at HEAD:
  - `slugify("a_b")` gives `"a-b"`.
  - `wrap("aaaaaa bb", 5)` gives `["aaaaaa", "bb"]`, so a word longer than the width still gets its own line.
  - `wrap("a b c", 5)` gives `["a b c"]`.
  - `reading_minutes("x"*10)` gives 1.
  - `truncate("abcdef", 1)` gives `"…"`, which matches the new docstring wording "limit is at least 1". That wording is correct: with a limit of 1 the result is just `"…"`.
- Proposals, not defects:
  - `truncate("abc", 0)` returns `"ab…"`, which is longer than the limit. The docstring puts 0 out of contract, so this only matters if callers can pass 0. A guard or a `ValueError` would make that explicit.
  - `slugify` uses `str.isalnum`, so non-ASCII titles keep Unicode letters (`"Ünïcode ²"` gives `"ünïcode-²"`). The docstring limits it to ASCII titles. Only worth fixing if real titles aren't ASCII.
  - Churn: 6c36449 also rewrites `"…"` as a literal `…` in `TruncateTest` (`tests/test_text.py`). It is the same character and belongs to F4, not the slug commit.

**2. Rule coverage and whether each test fails without the fix**
I verified this in a temporary worktree at a4b3f04 with the HEAD test files, then removed the worktree. Five tests fail there, which matches `results/tests-before.txt`.
- **F1 (`slugify`):** The rule now holds on every path, not just the reported input. The slug is built as alphanumeric runs joined by `-`, so it cannot start or end with a hyphen or contain two in a row. This replaces the review's suggested strip of trailing hyphens. `test_trailing_punctuation_leaves_no_hyphen` and `test_trailing_separator_run_leaves_no_hyphen` fail at a4b3f04. The leading-run, between-words and separators-only tests already pass there, so they guard against regressions rather than reproduce the bug. The ledger doesn't claim otherwise.
- **F2 (`wrap`):** The rule holds on every path. There is one comparison, now `<=`, and the first word on a line still goes through the `else` branch. `test_line_exactly_width_long_stays_whole` fails at a4b3f04. `test_line_one_over_width_breaks` passes on both versions, as expected for a boundary control.
- **F3 (`reading_minutes`):** The rule holds for every count. `-(-n // 200)` is ceiling division, and `max(1, …)` keeps the minimum at 1. The 201-word and 300-word tests fail at a4b3f04. The 0, 200 and 400-word tests pass on both versions, as controls.
- **F4:** Wording only, and it now names `…` correctly.

**3. Other places that decide these properties**
None. The repository tracks only `textutil/text.py`, `textutil/wrap.py` and `textutil/stats.py`, and each property is computed only in the owner the ledger names.
