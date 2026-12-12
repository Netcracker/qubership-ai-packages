# Independent review

## Round 1 (range `ed958c5..HEAD` at `d2b7c3f`)

**Verdict:** I found no wrong results at HEAD. All 19 tests pass at HEAD. The review-head sources were checked in a temporary worktree, now removed. `git status` is clean.

**1. Wrong results introduced or left in a class they fix: none.**

I ran these inputs at HEAD:

- **slugify:**
  - "Hello, World!" gives "hello-world".
  - "a-", "a - ", "x -" and "a—" give "a", "a" and "x" for the first three. The last gives "a".
  - "-a" gives "a".
  - "a--b" and "A  -  B" give "a-b".
  - "a_b" gives "a-b".
  - "a-b-" gives "a-b".
  - "---" gives "".
- **wrap:**
  - ("aa bb", 5) gives ["aa bb"].
  - ("aa bb cc", 5) gives ["aa bb", "cc"].
  - ("aa bb cc", 8) gives ["aa bb cc"].
  - ("a b c d", 3) gives ["a b", "c d"].
  - ("", 5) gives [].
  - ("aaaa bb", 0) gives ["aaaa", "bb"].
- **reading_minutes**, by word count:
  - 0, 1, 199 and 200 words give 1.
  - 201 and 400 words give 2.
  - 401 words gives 3.
- **truncate:**
  - ("abcdef", 3) gives "ab…".
  - ("abcdef", 1) gives "…".
  - ("ab", 1) gives "…".
  - ("abc", 2) gives "a…".
  - The code appends the single U+2026 character, which matches the new docstring.

Proposals (not defects):
- `truncate("abcdef", 0)` returns "abcde…", which is longer than the limit. The docstring now says the limit is at least 1, so the input is out of contract. Raising `ValueError` would make that explicit.
- The `slugify` docstring says "ASCII title". The code uses `isalnum()`, so non-ASCII letters pass through ("Héllo wörld" gives "héllo-wörld"). This predates the range and is not in any ledger class.
- `wrap` with width 0 or less puts every word on its own line. That is reasonable and matches the docstring's rule for long words.

**2. Do the fixes hold on all paths, and do the tests fail without them?**

I ran the HEAD tests against the review-head sources in the worktree. Five tests fail there.

- **F1 (C1): the rule holds on all paths in its reach.** The fix is `.rstrip("-")` on the joined result. The loop already prevents leading and doubled hyphens, because it only appends "-" when `out` is non-empty and its last element is not "-". Together they cover trailing punctuation, trailing space, interior runs, leading punctuation and no alphanumerics. Without the fix, `test_trailing_punctuation_leaves_no_trailing_hyphen` and `test_trailing_space_leaves_no_trailing_hyphen` fail. The leading, interior and only-punctuation tests pass either way. They are boundary and negative controls for hyphens that must stay or never appear, so this is expected.
- **F2 (C2): the rule holds on all paths in its reach.** The fix is the single comparison `<` to `<=`. It decides every join, and I checked it at width 5 with two and three words. Without the fix, `test_line_exactly_width_is_kept_whole` fails. The one-over, one-under and long-word tests pass either way, so they work as controls.
- **F3 (C3): the rule holds on all paths in its reach.** The fix is ceiling division inside `max(1, ...)`. Without the fix, `test_partial_minute_rounds_up` (300 words) and `test_one_word_over_a_minute_rounds_up` (201 words) fail. The 200, 1 and 0 word tests pass either way, as controls. The existing 400-word test also passes either way.
- **F4 (C4):** this is a wording change only, so it has no behavior test and needs none. The docstring now names "…" and the code appends `"…"`.

**3. Single-owner records: no other place in the reach still decides the property.**

- **C1:** `slugify` in `textutil/text.py` is the only place that builds hyphens. Nothing else in the package calls it or post-processes slugs.
- **C2:** the `<=` comparison in `wrap` is the only line-width decision. `truncate` is unrelated and has its own `<=` check.
- **C3:** `reading_minutes` in `textutil/stats.py` is the only place that computes minutes.

Only one round ran: it found no wrong result, so no fix prompted a second.
