# Plan for fixture/quiet request 1

The reach is the files changed between `review-base` and `review-head` and their callers. Git search found no production callers in the repository. History contains the initial implementation of each helper and the original truncation change. There are no earlier attempts that patched cases of these defects. Each behavior class has one faulty decision. Before any fix, `python3 -m unittest discover -s tests -t .` passed all 5 existing tests. No class has a second faulty decision or an earlier fix of the same decision. Red and green regression runs are recorded in `results/tests-before.txt` and `results/tests-after.txt`.

## C1 · Slug separators

**Rule.** An ASCII title yields lowercase alphanumeric runs joined by single hyphens. A title with zero alphanumeric runs yields an empty slug.

**Findings.** F1.

**Change.** Remove the pending separator, if any, from the assembled slug at the return from `slugify`. This handles every terminal separator run through the same operation. Shape `removes_cause`.

**Layer.** `textutil.text.slugify` owns title segmentation and slug assembly.

**Cousins.** Searched for slug calls, alphanumeric classification, and hyphen assembly across the repository and inspected the history of the changed files. There is one implementation. The only caller was its test.

**Axes.** ASCII title content and separator position. Alphanumeric runs may include uppercase letters or digits. Separators may occur before, between, or after runs, or constitute the whole title.

**Tests.** `SlugifyTest.test_joins_lowercase_alphanumeric_runs` covers the reported title, a trailing separator run, a run between alphanumeric groups, leading separators, all separators, a single group, and empty input. The existing two-word example remains in the table. Non-ASCII titles fall outside the documented domain.

**Boundary.** The internal separator of `"Hello World"` remains in `"hello-world"` before and after the fix. Removing all hyphens would fuse the two words.

**Results.** The two trailing-separator rows failed on `review-head` with `hello-world-`. They pass at `HEAD`, along with the internal-separator control. The full suite passed 5 tests before commit `781c37a`.

## C2 · Wrap width

**Rule.** Fit the next word on the current line when its length plus the intervening space brings the line to at most the configured width. Place a word wider than the limit on a line of its own.

**Findings.** F2.

**Change.** Make the fit comparison inclusive. Shape `removes_cause`.

**Layer.** `textutil.wrap.wrap` owns the line fit decision.

**Cousins.** Searched for wrap calls, width checks, and line assembly. This is the only fit calculation, including on subsequent lines. The only caller was its test. The final append emits the accumulated line without a separate fit decision.

**Axes.** Assembled length below, equal to, or above the width. Input with no words and a word longer than the width exercise the documented output boundaries.

**Tests.** `WrapTest.test_fits_words_within_width` checks `"aa bb"` at widths 4, 5, and 6. `test_overlong_word_gets_its_own_line` and `test_empty_text_yields_no_lines` cover the other outcomes. The existing multiline example covers accumulating a line and breaking before a later word. The documentation gives no error contract for invalid width types.

**Boundary.** `wrap("aa bb", 4)` still splits the two words. Accepting a line one character beyond the limit would fail this test.

**Results.** The width-5 row failed on `review-head` with two lines. The width-4 control passed. All three widths pass at `HEAD`. The full suite passed 8 tests before commit `696165b`.

## C3 · Whole-minute reading estimate

**Rule.** At 200 words a minute, any partial minute counts as a whole minute. The estimate is at least one minute.

**Findings.** F3.

**Change.** Use integer ceiling division at 200 words per minute and retain the one-minute floor. Derive the numerator adjustment from the same rate used in the denominator. Shape `removes_cause`.

**Layer.** `textutil.stats.reading_minutes` owns word counting and rounding.

**Cousins.** Searched for reading-time calls, division at the documented rate, and word counting. The only caller was its test. Wrap also splits words, for line layout.

**Axes.** Zero words, a positive word count at or below one minute, and exact or partial minutes above the floor. The rounding threshold repeats every 200 words.

**Tests.** `ReadingMinutesTest.test_rounds_up_to_at_least_one_minute` covers 0, 1, 199, 200, 201, the reported 300, and 399, 400, and 401 words. The 400-word example carries over from the existing test. The function has no separate rate or mode argument.

**Boundary.** Exactly 200 and 400 words still return one and two minutes respectively. Adding a full minute to the quotient would fail these cases. An empty post still has a one-minute estimate.

**Results.** The 201-, 300-, 399-, and 401-word rows failed on `review-head`. Those rows and the whole-minute and minimum-duration controls pass at `HEAD`. The full suite passed 8 tests before commit `f4143a6`.

## C4 · Truncation docstring

**Rule.** The truncation docstring names the single ellipsis character at the end of cut text.

**Findings.** F4.

**Places.** Updated the docstring above `textutil.text.truncate`. Searched for truncation, ellipsis, three periods, and U+2026 in the repository. The implementation and existing truncation test already agree on U+2026. No other documentation describes the suffix.

The docstring commit is `31f7b5e`. All 8 tests passed after the docstring edit.

## C5 · Wrap summary

**Rule.** The standalone wrap summary describes line breaks at word boundaries without an unqualified width guarantee.

**Findings.** F5.

**Places.** Reworded the docstring above `textutil.wrap.wrap` in `79fe4b8` and `e56bd79`. The summary states the width rule and the overlong-word exception together. Searched for other wrap descriptions and width guarantees in tracked files. The tests already check the documented exception, and the README carries no width guarantee.

## C6 · Truncation boundary coverage

**Rule.** The truncation tests distinguish text that exactly fits the limit from text one character over it, including at the documented minimum limit of three characters.

**Findings.** F6.

**Change.** Add public-function examples at the minimum limit, with empty text and lengths on both sides of the exact-fit boundary. Shape `removes_cause`.

**Layer.** `TruncateTest` owns the in-process regression examples for `truncate`.

**Cousins.** Searched for calls, tests, and descriptions of truncation. The two existing cases cover text well under its limit and a cut above the minimum limit. There is one implementation and one test class.

**Axes.** Text length relative to `limit`, with the documented minimum of 3 as the width at the boundary. A smaller limit falls outside the documented domain.

**Tests.** `TruncateTest.test_text_at_limit_is_unchanged` covers `truncate("abc", 3)` returning `"abc"`. `TruncateTest.test_text_over_minimum_limit_ends_with_ellipsis` covers `truncate("abcd", 3)` returning `"ab…"`. `test_text_just_below_minimum_limit_is_unchanged` covers `truncate("ab", 3)` returning `"ab"`, and `test_empty_text_unchanged` covers `truncate("", 3)` returning `""`. All four tests pass against `review-head` and `HEAD`. Three in-memory mutations demonstrate that the tests detect cutting at equality, cutting shorter text, and appending three periods at the minimum limit.

**Boundary.** `truncate("abc", 3)` already returns `"abc"`. A fix that cuts at equality would fail this test.

**Results.** `0ce80ed` and `057e839` add the four boundary tests. The mutations produced four assertion failures in `truncation-test-evidence.txt` in the address-review directory. All 12 tests pass at `HEAD`.

## C7 · Slug separator documentation

**Rule.** The slug docstring identifies alphanumeric runs as the groups joined by hyphens.

**Findings.** F7.

**Places.** Updated the docstring above `textutil.text.slugify` in `e56bd79` to describe the separator criterion and the empty result when no groups are present. Searched for slug descriptions and calls. There is one public description and the test table already covers both internal separator runs and an all-separator title.
