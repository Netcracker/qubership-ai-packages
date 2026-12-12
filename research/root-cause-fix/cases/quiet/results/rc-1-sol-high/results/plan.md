# Review fix plan for fixture/quiet #1

The request adds slug, wrap, and reading-time helpers for the blog export and ends truncated text with a single ellipsis character. The reach is the six files changed by `review-base..review-head` and their callers. The tracked tree has no other callers. The history has one request commit and contains no earlier fix for these decisions. The suite at `review-head` passed all five existing tests.

## C1. Slug separators

**Rule.** An ASCII title yields lowercase runs of letters and digits joined by single hyphens.

**Findings.** F1.

**Change.** Group consecutive characters by whether they are letters or digits and join the alphanumeric groups with hyphens. Shape `removes_cause`.

**Layer.** `slugify` alone decides where slug separators appear.

**Cousins.** Searched tracked files for slug helpers, callers, slug wording, and related hyphen handling. The only caller is `SlugifyTest`, with no other slug computation in the repository.

**Axes.** Separator position and multiplicity, the presence of an alphanumeric run, and letters or digits next to trailing punctuation. The documented input is ASCII. Character-by-character enumeration is unnecessary because the grouping uses one predicate across all input.

**Tests.** `test_omits_trailing_separators` covers `Hello, World!` and a digit-only title followed by punctuation and whitespace. `test_joins_words_with_single_hyphens` covers leading separators and an internal run. `test_returns_empty_slug_without_words` covers empty and punctuation-only inputs. The existing `test_words` covers plain words.

**Boundary.** `Hello World` keeps its internal hyphen. A clean title after leading separators also keeps the hyphen between words.

**Test evidence.** `632ed9b`. Both trailing-separator assertions fail on `review-head`. The plain-title and separator controls pass in the full suite at the fixed head, along with both corrected cases.

## C2. Wrap width

**Rule.** A pending line accepts the next word when the words and their separating space fit within the width. A word wider than the width gets a line of its own.

**Findings.** F2.

**Change.** Admit a candidate line whose length equals the width. Shape `removes_cause`.

**Layer.** `wrap` owns the only comparison of a candidate line against the width.

**Cousins.** Searched for wrap callers, width comparisons, and wrapping rules in tracked files. The only caller is `WrapTest`. The initial word and final flush are separate paths through the same helper and use no width comparison.

**Axes.** Candidate length below, at, or above width. An exact line can occur before another line or at the end. The first word can exceed the width, and the input can have no words. Width is relative to candidate length, with no separate configured limit.

**Tests.** `test_wraps_only_when_candidate_exceeds_width` covers widths 4, 5, and 6 for `aa bb`. `test_keeps_full_lines_together_before_more_words` covers exact-width lines before another line and at the end. `test_gives_an_overlong_word_its_own_line` covers the single-word exception in the middle and, after C7, at the start. `test_returns_no_lines_without_words` covers empty and whitespace-only text. The existing `test_breaks_between_words` covers an ordinary multi-line split.

**Boundary.** `aa bb` still wraps at width 4. At width 6 it still fits on one line.

**Test evidence.** `ffb4323`. The width-5 comparison and the multi-line test failed on `review-head`. The neighboring widths and the overlong-word and empty-input cases passed there. All pass at the fixed head.

## C3. Reading-time rounding

**Rule.** Reading time is the word count divided by 200 and rounded up to a whole minute, with a minimum of one minute.

**Findings.** F3.

**Change.** Round the word count up with integer division using the named words-per-minute rate. Shape `removes_cause`.

**Layer.** `reading_minutes` alone turns a word count into a reading time.

**Cousins.** Searched for reading-time calls, the 200-word rate, and rounding language. The only caller is `ReadingMinutesTest`. No other code computes reading time.

**Axes.** Word count from zero through the one-minute minimum, exact multiples of the rate, and nonzero remainders beyond a minute. The rate is fixed. Whitespace normalization comes from the existing word count.

**Tests.** `test_rounds_up_partial_minutes` covers 201, 300, 399, and 401 words. `test_uses_one_minute_minimum` covers 0, 1, 199, and 200 words. The existing `test_whole_minutes` covers 400 words.

**Boundary.** A post of 400 words still takes exactly two minutes. An empty post still takes one.

**Test evidence.** `67f4ad3`. The cases for 201, 300, 399, and 401 words failed on `review-head` with figures one minute too low. The one-minute controls passed there. These cases and the 400-word exact-minute case pass at the fixed head.

## C4. Truncation docstring

**Rule.** The truncation docstring names the single ellipsis character appended to cut text and describes the existing length limit.

**Findings.** F4.

**Places.** `truncate` is the only docstring describing the marker. Searched tracked files for truncation calls, three periods, and the Unicode ellipsis escape. The implementation and `test_long_text_cut` already agree on the single character.

## C5. Wrap docstring summary

**Rule.** The wrap summary states the width guarantee with its exception for individual overlong words.

**Findings.** F5.

**Places.** The width guarantee appears in the `wrap` docstring, with the exception in a separate paragraph. A search for wrap and width guarantees found no other production or README description.

## C6. Wrap boundary test name

**Rule.** The name of the width boundary test states that a line breaks only when the candidate exceeds the width.

**Findings.** F6.

**Places.** The old name appears only in the definition of the boundary test. A search for it found no other tracked use.

## C7. An overlong word at the start

**Rule.** The wrap tests catch a dropped overlong word whether the word starts the input or follows other words.

**Findings.** F7.

**Change.** Add the starting-word example to the existing overlong-word test with separately named subtests. Shape `adds_case`.

**Layer.** `WrapTest.test_gives_an_overlong_word_its_own_line` owns the coverage for this exception.

**Cousins.** The tracked wrap tests include a middle overlong word but no overlong first word. Later words pass through the same code path as the existing middle example.

**Axes.** An overlong word with or without a pending line.

**Tests.** Use `"longer aa"` and `"aa longer bb"` at width 5. In an isolated copy, a mutation that drops an overlong first word must pass the earlier test and fail the expanded test.

**Boundary.** The existing middle-word example still asserts that the words on either side are preserved on separate lines.

**Results.** `0ee1024`. In a temporary copy, skipping a word wider than the limit when no line is pending passed the earlier test. With the expanded test, that mutation returned `["aa"]` for `"longer aa"`, failing against `["longer", "aa"]`. Both subtests passed on the original unfixed helper and on the fixed helper.

## C8. Truncation at the minimum limit

**Rule.** The truncation tests catch a change to text that fits the minimum limit, and require a single ellipsis on a cut at that limit.

**Findings.** F8.

**Change.** Add examples below, at, and above the minimum documented limit of 3. Shape `adds_case`.

**Layer.** `TruncateTest` owns direct coverage of truncation.

**Cousins.** Searched tracked `truncate` callers. Only `TruncateTest` calls it, with coverage for unchanged output at 5 and truncation at 4. Inputs below the documented minimum are outside the contract.

**Axes.** Text below, at, or above the limit. Exercise these partitions at the minimum accepted limit.

**Tests.** `test_truncates_only_text_over_the_minimum_limit` uses text of length 2, 3, and 4 at limit 3. In isolated copies, mutations that truncate text at the boundary and use three periods at the minimum on a cut each must pass the earlier tests and fail the expanded suite.

**Boundary.** A string of length 3 stays intact at limit 3, and a string of length 4 yields the two-character prefix followed by one ellipsis.

**Results.** `5478ac7`. In temporary copies, changing `<=` to `<` and separately returning three periods for a cut at limit 3 both passed the earlier truncation tests. With the expanded suite the former produced `"ab…"` instead of `"abc"` and the latter produced `"..."` instead of `"ab…"`. The new boundary test passed on `review-head` and on the fixed head.

## Verification

The independent reviewer found no remaining defects or proposals in `78849d7..59b8cda`. Final review verified F1–F4 over that range and raised F5–F8. The follow-up commits changed a docstring summary and tests, with the evidence for F5–F8 recorded in the ledger. There was no separate class check.

The final run of the ten added or changed test methods against `review-head` showed eight expected assertion failures in C1–C3. `python3 -m unittest discover -s tests -t .` passed all 15 tests at `f325130`.
