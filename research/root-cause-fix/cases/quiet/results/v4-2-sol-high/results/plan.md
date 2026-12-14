# Address-review plan

Local request `fixture/quiet#1`, starting at `fdac373e2cf8ce72fb16f969fdceaf327a51cfc4` (`review-head`).

The reach is the six files changed by the request and any untouched callers. Searching all tracked source, tests, and documentation found the helper names and computations in their definitions and tests. The repository history has no earlier fixes for these decisions.

Each behavior class has one decision to fix and no recurring defect. The plan uses regression tests for those decisions.

Baseline on `review-head`: `python3 -m unittest discover -s tests -t .` passed all five original tests. Run the new tests against a clean archive of `review-head` and capture their output. On the request branch, run the whole suite after each behavior fix and commit that class before applying the next fix. Commit the docstring edit separately, then run independent and final reviews.

## C1. Hyphens in slugs

**Rule.** In a slug from an ASCII title, a single hyphen separates adjacent runs of letters or digits, and separators at the edges contribute nothing.

**Findings.** F1.

**Change.** Trim terminal hyphens from the assembled slug at the return. The existing loop handles uppercase letters, digits, leading separators, and interior separator runs. Shape `removes_cause`.

**Layer.** `textutil.text.slugify` is the sole owner of the slug.

**Cousins.** Searched for `slugify`, alphanumeric classification, and separator handling. The only callers are unit tests. No other site builds a slug.

**Axes.** Separators can appear before, between, or after alphanumeric runs. A title can have one or more runs, only separators, or no characters. The affected path includes single separators and runs of punctuation or whitespace after letters or digits.

**Tests.** `SlugifyTest.test_omits_trailing_punctuation` covers the reported title. `test_omits_trailing_separator_run` covers a digit followed by mixed separators and retains an interior separator. `test_omits_leading_separators`, `test_separator_only_title_is_empty`, and `test_empty_title_is_empty` cover the other partitions alongside the existing `test_words`.

**Boundary.** `Hello World` must retain its interior hyphen. The leading-separator case must retain the trailing digit.

**Results.** The report's title returned `hello-world-` and the mixed-separator title returned `release-2-` on `review-head`. Both expected slugs pass at `42d690c`, where all 10 tests passed. Leading and interior separator controls pass on both revisions. No wrong cousins were found.

## C2. Line width in wrapping

**Rule.** Append the next word to a nonempty line if the word and its separating space fit within the width, including a combined length equal to the width. An overlong word takes its own line.

**Findings.** F2.

**Change.** Make the width comparison inclusive. Shape `removes_cause`.

**Layer.** `textutil.wrap.wrap` owns the word-append decision.

**Cousins.** Searched for `wrap`, width comparisons, and space-joined word lines. The initial-word path in `wrap` already admits words as required. The only callers are unit tests. No other helper computes a candidate width.

**Axes.** The candidate line is below, at, or above the width. The candidate can occur before or after a line break. An overlong word goes on a line of its own, and empty input yields no lines.

**Tests.** `WrapTest.test_keeps_words_that_fill_width` covers the reported pair. `test_keeps_words_that_fill_width_after_break` covers a later exact-width line after splitting input whitespace. `test_breaks_when_words_exceed_width_by_one`, `test_puts_overlong_word_on_its_own_line`, and `test_empty_text_has_no_lines` cover the boundaries and empty input. Existing `test_breaks_between_words` keeps a pair just under the limit together.

**Boundary.** The pair that fills width 5 must still split at width 4.

**Results.** At width 5, `review-head` split both the reported pair and the pair after a line break. Both exact-width cases pass at `badbb5d`, where all 15 tests passed. The width-4, overlong-word, and empty-text controls pass on both revisions. No wrong cousins were found.

## C3. Partial reading minutes

**Rule.** At 200 words per minute, return the ceiling of the word count divided by 200, with a minimum of one minute.

**Findings.** F3.

**Change.** Compute the ceiling with integer arithmetic before applying the minimum. Shape `removes_cause`.

**Layer.** `textutil.stats.reading_minutes` owns the reading-time estimate.

**Cousins.** Searched for `reading_minutes`, word counts, and the 200-word rate. The only callers are unit tests. No other site converts word counts to minutes.

**Axes.** Zero words, positive counts below 200, exact multiples of 200, and counts with a remainder above 200. Test the neighbors of exact-minute boundaries and the reported 300-word count.

**Tests.** `ReadingMinutesTest.test_rounds_partial_minutes_up` covers 201, 300, 399, and 401 words. `test_one_minute_through_two_hundred_words` covers 0, 199, and 200 words. The existing `test_whole_minutes` covers 400 words.

**Boundary.** The 200- and 400-word cases must return one and two minutes respectively.

**Results.** On `review-head`, 201, 300, and 399 words returned one minute, and 401 words returned two. At `8ecde10`, the first three counts return two and 401 returns three. All 17 tests passed. The minimum and exact-minute controls pass on both revisions. No wrong cousins were found.

## C4. The truncation docstring

**Rule.** Documentation for `truncate` names the single ellipsis character appended when text is cut.

**Findings.** F4.

**Places.** Update the docstring in `textutil/text.py`. The search for `truncate`, ellipsis wording, and both suffix spellings found this docstring as the only stale description. `TruncateTest.test_long_text_cut` already expects the single character.

Commit `1b28ebf` updates the docstring. All 17 tests passed.

## C5. The wrap docstring summary

**Rule.** The wrap summary states the width rule with its exception for an overlong word on its own line.

**Findings.** F5.

**Places.** The summary at `textutil/wrap.py:5` states a maximum width. The next paragraph makes an exception for overlong words. Combine the condition and the exception in the summary so it is accurate when shown by itself. A search for the width and overlong-word wording found these two statements in the same docstring. `WrapTest.test_puts_overlong_word_on_its_own_line` demonstrates the exception.

Commit `5031498` updates the summary. All 17 tests passed.

## C6. The width unit in the wrap summary

**Rule.** The wrap summary states that width is measured in characters.

**Findings.** F6.

**Places.** The C5 edit removed the word “characters” from the summary. Restore the unit in the summary alongside the overlong-word exception. Searched the source, tests, and README for the width wording and length calculation. The summary is the only user-facing description of the unit, and `len(word)` measures characters.

Commit `64a5b02` restores the unit. All 17 tests passed.
