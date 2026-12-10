# Plan for fixture/quiet request 1

The request adds slug, wrap, and reading-time helpers for the blog export and ends truncated text with a single ellipsis character. The starting revision is `f088925ddcdc4e41449499bb15a027d2ac28ab42` (`review-head`). The original suite passed all 5 tests with `python3 -m unittest discover -s tests -t .`.

The owner asked to fix every finding, authorized tests, lint rules, and test runner changes, and approved proceeding with the plan. All four findings are in scope.

## C1. Slug separators

**Rule.** A slug for an ASCII title consists of lowercase alphanumeric runs joined by a single hyphen, with hyphens only between runs.

**Findings.** F1.

**Change.** Remove any trailing separator from the assembled slug before returning it. `removes_cause`.

**Layer.** `slugify` owns slug formatting.

**Cousins.** Searched tracked source, tests, and README for `slug`, `isalnum`, and hyphen assembly. Found the implementation and its unit test, with no separate slug formatter or production caller. The history has only the introduction of `slugify`.

**Axes.** Separator position and run length, and presence of ASCII letters and digits. An internal run joins words. Leading and trailing runs are discarded. A title with no alphanumerics produces an empty slug.

**Tests.** `SlugifyTest.test_discards_trailing_punctuation` uses the reported title. `test_discards_trailing_separator_runs` covers a mixed run including whitespace. `test_joins_alphanumeric_runs_with_one_hyphen` covers leading separators, repeated internal separators, and digits. `test_returns_empty_slug_without_alphanumerics` covers empty and separator-only titles. The existing `test_words` covers an ordinary internal separator. Unicode titles fall outside the documented ASCII domain.

**Boundary.** `"Hello World"` must keep its internal hyphen. The leading and repeated internal separators in `" --Release...42"` must still produce `"release-42"`.

**Results.** The two trailing-separator regressions failed on `review-head` with extra hyphens. The other added slug cases passed there. With `5a283a0`, all 9 tests then present passed.

## C2. Inclusive wrap width

**Rule.** A word joins the current line when the result fits within the width, including equality. A word wider than the width gets its own line.

**Findings.** F2.

**Change.** Use the inclusive width comparison when adding a word. `removes_cause`.

**Layer.** `wrap` owns line fitting.

**Cousins.** Searched tracked source, tests, and README for `wrap`, `width`, and line-length comparisons. Found one fit decision and one existing unit test. Both line output paths use the same fit decision. History contains only the introduction of `wrap`.

**Axes.** Candidate length below, equal to, or above the requested width. Text can have no words, a word wider than the width, or multiple words that can fit together. Whitespace is reduced to a single separator between words.

**Tests.** `WrapTest.test_respects_line_width` uses the reported example at width 5 and its neighbors at widths 4 and 6. `test_puts_an_overlong_word_on_its_own_line` covers an overlong word between short words. `test_returns_no_lines_for_whitespace_only` covers the no-word path. Existing `test_breaks_between_words` covers flushing a nonempty line before the end. No other wrap entry point takes the same decision.

**Boundary.** At width 4, `"aa bb"` must still split. At width 6 it must still fit. Both controls pass before the fix.

**Results.** Width 5 split the line on `review-head`. Widths 4 and 6 and the other new wrap cases passed there. With `f6b327b`, all 12 tests then present passed.

## C3. Round reading minutes up

**Rule.** Reading time is the number of words divided by 200 and rounded up to a whole minute, with a minimum of one minute.

**Findings.** F3.

**Change.** Compute the ceiling with integer arithmetic and keep the one-minute minimum. `removes_cause`.

**Layer.** `reading_minutes` owns the estimate.

**Cousins.** Searched tracked source, tests, and README for `reading_minutes`, `200`, and rounding language. Found one computation and its unit test. History contains only the introduction of `reading_minutes`.

**Axes.** The word count is zero, below one minute, an exact multiple of 200, or partway through a minute. The nonnegative word count starts at 0 and has no specified upper limit.

**Tests.** `ReadingMinutesTest.test_rounds_partial_minutes_up` covers the reported 300 words, 201 just above the first exact minute, and 399 and 401 around the next exact minute. `test_returns_at_least_one_minute` covers zero words and the positive counts 1 and 199. `test_counts_exactly_200_words_as_one_minute` and existing `test_whole_minutes` cover 200 and 400. Word counts are derived from text, so negative counts cannot enter the function.

**Boundary.** A 400-word post must take two minutes. An implementation that adds one to every quotient would return three. A blank post must still take one minute.

**Results.** All four partial-minute cases rounded down on `review-head`. The added minimum and exact-minute cases passed there, and the existing 400-word case passed in the original suite. With `123056b`, all 15 tests passed.

## C4. Truncation docstring

**Rule.** Documentation describes the suffix for cut text as the single ellipsis character (…).

**Findings.** F4.

**Places.** Searched source, tests, and README for `truncate`, `ellipsis`, the three-dot suffix, and `\u2026`. The stale text is in the `truncate` docstring. Its implementation and `TruncateTest.test_long_text_cut` already use the single character. The docstring owns this description.

The docstring fix is `e237f0f`. The suite passed all 15 tests after that commit. Each behavior class had one decision and no earlier attempted fix, so there was no separate class-wide check to build.

## C5. Wrap summary

**Rule.** The standalone wrap summary states the width exception for an overlong word.

**Findings.** F5.

**Places.** The `wrap` docstring is the only caller-facing statement of the width guarantee in the source, tests, and README. Move the overlong-word exception into its summary and retain the word-boundary and width contract.

Commit `55a15ad` puts the exception in the summary. The 16-test suite, including the overlong-word case, passes.

## C6. Wrap tests with mixed whitespace

**Rule.** The exact-width tests exercise a multi-character separator between words and assert one separating space in the result.

**Findings.** F6.

**Change.** Add an exact-width test with mixed whitespace around and between the words. `adds_case`.

**Layer.** `WrapTest` owns the direct assertions for `wrap`.

**Cousins.** Searched all `wrap` calls. The neighboring width cases and README contain no other test of interword whitespace normalization.

**Axes.** A single input space or mixed whitespace between words, at the width at which the normalized line fits exactly.

**Tests.** `WrapTest.test_normalizes_whitespace_on_an_exact_width_line` expects `["aa bb"]` for `"  aa\t \nbb "` at width 5. Verify the test catches a temporary implementation that splits only on ASCII spaces after trimming the input.

**Boundary.** The existing width-5 case with a single space keeps its one-line result with or without that temporary defect.

**Results.** The 15 tests at `e237f0f` passed with the temporary splitter. The new test failed on that splitter with `["aa\t", "\nbb"]` and passed with `["aa bb"]` on commit `87d2762`. The full suite passed all 16 tests. The new test also failed on the original strict width comparison at `review-head`.

## C7. Empty wrap input

**Rule.** The no-word wrap test asserts no lines for an empty string as well as a nonempty whitespace-only string.

**Findings.** F7.

**Change.** Add the empty string as a named subtest beside the existing whitespace-only case. `adds_case`.

**Layer.** `WrapTest` owns the direct assertions for `wrap`.

**Cousins.** Searched all `wrap` calls. The whitespace-only test is the only existing test of the no-word return path.

**Axes.** Zero characters, or a positive number of whitespace characters with no words. Nonempty text containing words is covered by the existing wrap tests.

**Tests.** `WrapTest.test_returns_no_lines_without_words` asserts `[]` for `""` and `" \n\t"`. Verify the empty-input assertion catches a temporary implementation that returns a blank line for the empty string.

**Boundary.** Whitespace-only input still produces no lines with or without that temporary defect. Nonempty input with words keeps the lines asserted by the width tests.

**Results.** The 15 tests at `e237f0f` passed with the temporary blank-line return for empty input. The new empty subtest failed with `[""]`; the whitespace-only subtest passed. Both passed with the original wrap implementation at `review-head` and the repaired implementation at `893cd1e`. The full suite passed all 16 tests.

The independent review and final-review run 1 examined `f088925..e237f0f`. Independent review found no wrong results or proposals. Final review supported F1 through F4 and identified F5 through F7. Those follow-up commits changed wording and tests only. The final-review inputs as they stood at run 1 are preserved in `.git/address-review/1/final-review-run-1/`.

On the final head `55a15ad`, `python3 -m unittest discover -s tests -t .` passed all 16 tests. The 11 added or changed tests produced eight expected assertion failures against `review-head`. See `results/tests-before.txt` and `results/tests-after.txt`.
