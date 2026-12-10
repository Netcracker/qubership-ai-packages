# Review fixes for fixture/quiet #1

## Scope and baseline

The request adds slug, wrap, and reading-time helpers and uses a single ellipsis
character at the end of truncated text. The fix reaches the files changed from
`review-base` to `review-head` and their callers. A repository-wide search for
the helper names and their rules found only the implementations and their unit
tests. Git history contains the initial addition of each helper and no earlier
fixes for these decisions.

The starting checkout was clean at `229e225`. All five existing tests passed
under `python3 -m unittest discover -s tests -t .`. Each behavior class has one
owner and one defective decision. The plan uses regression tests through the
existing suite. The user approved all four fixes and proceeding with this plan.

## C1. Slug word separators

**Rule.** A slug for an ASCII title consists of lowercase alphanumeric words
joined by single hyphens. A separator at a title boundary contributes no hyphen.

**Findings.** F1.

**Change.** Extract consecutive alphanumeric characters as words after
lowercasing the title. Join the words with a hyphen (`removes_cause`).

**Layer.** `textutil.text.slugify` owns the only slug computation.

**Cousins.** Searched the repository for `slug`, `isalnum`, and hyphen joins.
Only `slugify` computes the slug. The existing test calls that function directly.

**Axes.** The title may have separating characters at the start, in the
interior, at the end, or at both ends. The title can contain no words.
Non-ASCII titles and non-string values are outside the documented input domain.

**Tests.** Keep `SlugifyTest.test_words`. Add
`SlugifyTest.test_joins_only_alphanumeric_words` with named subtests for the
reported title, trailing separators after one word, both ends with repeated
separators and a digit, leading punctuation, interior punctuation, a mixed-case
alphanumeric word, a title made of separators, and empty text.

**Boundary.** The result for `"Hello, World"` keeps the interior hyphen on both
revisions. It differs from the reported title by its final punctuation.

**Results.** Fixed in `c90d62c`. Three subtests failed on `review-head`. All
slug subtests passed after the fix, including the interior punctuation control.

## C2. Wrap width

**Rule.** A word stays on the current line when its addition, including the
separating space, brings the line to at most the requested width. An oversized
word occupies its own line.

**Findings.** F2.

**Change.** Accept equality in the line-fit comparison (`removes_cause`).

**Layer.** `textutil.wrap.wrap` owns the only line-fit computation.

**Cousins.** Searched for `wrap`, line width, and other length comparisons in
the repository. Only `wrap` decides line fit. No production callers are present.

**Axes.** The next word can leave the candidate line under, at, or over the
limit. A line can start with an exact-width or oversized word. Text can have
multiple lines or no words. A minimum width and error behavior for invalid
width types are unspecified. The fix preserves the single-word path.

**Tests.** Keep `WrapTest.test_breaks_between_words`. Add
`WrapTest.test_respects_width_at_word_boundaries` for `"aa bb"` at widths 4,
5, and 6, multiple exact-width lines, a word exactly as wide as the limit,
an oversized word, and empty and whitespace-only text.

**Boundary.** At width 4, `"aa bb"` still splits into two lines. This catches
a comparison that always appends the next word or disregards the separator.

**Results.** Fixed in `33c818e`. Both exact-fit subtests failed on `review-head`.
All wrap subtests passed after the fix, including the width 4 control.

## C3. Reading-time rounding

**Rule.** At 200 words per minute, reading time counts each partial minute
as a whole minute and returns at least one minute.

**Findings.** F3.

**Change.** Count whole minutes and remaining words with integer division.
Count one more minute when words remain and apply the existing minimum
(`removes_cause`).

**Layer.** `textutil.stats.reading_minutes` owns the only reading-time computation.

**Cousins.** Searched for `reading_minutes`, `200`, and other uses of
`text.split()`. Wrapping uses the same word-splitting primitive for line
layout. It does not calculate reading time.

**Axes.** Word count can be zero, a partial first minute, an exact multiple
of 200, or a whole minute with a remainder. The maximum word count is
unspecified. Non-string input has no defined result.

**Tests.** Keep `ReadingMinutesTest.test_whole_minutes` for 400 words. Add
`ReadingMinutesTest.test_counts_partial_minutes_as_whole` for 0, 1, 199,
200, 201, 300, 399, and 401 words.

**Boundary.** A 200-word post takes one minute on both revisions. A 201-word
post takes two. The 400-word case also guards against unconditionally adding
a minute after integer division.

**Results.** Fixed in `8e11583`. The 201-, 300-, 399-, and 401-word subtests
failed on `review-head`. All reading-time tests passed after the fix, including
the exact-minute controls.

## C4. Truncation docstring

**Rule.** The `truncate` docstring names the single ellipsis character the
function appends to shortened text. The summary states the conditional
append so it describes the operation even if the retained prefix ends in
an ellipsis.

**Findings.** F4 and F5.

**Places.** The `truncate` docstring in `textutil/text.py`. Searched for
`truncate`, `ellipsis`, `...`, and the Unicode escape in the request's files
and their callers. The other references are the implementation and unit tests.
The change corrects the docstring and preserves its minimum limit.

The first wording fix is `98a32be`. Final review found that its wording could
read as a guarantee about the number of terminal ellipses. In `b7f800d`, the
summary states the conditional append and the body states the pass-through
case. The direct run for `truncate("ab…de", 4)` prints `'ab……'` and the
updated docstring.

## C5. Wrap docstring

**Rule.** The `wrap` summary qualifies its width limit for an oversized word,
which occupies a line of its own.

**Findings.** F6.

**Places.** The `wrap` docstring in `textutil/wrap.py` describes the line-fit
behavior changed in C2. Searched for `width`, `breaking only between words`,
and `a line of its own`. The implementation and its tests express the same
exception. The summary is the only place stating an unconditional maximum.

The wording fix is `b7f800d`. The direct run for `wrap("a abcd b", 3)` prints
`['a', 'abcd', 'b']` and the updated docstring. The oversized-word subtest
checks that result.

## Test runs

The full suite passed after each commit. The recorded baseline run uses
the final regression tests with production code from `review-head`.
Nine subtests failed at the expected regressions. The full suite passed at
`b7f800d` with eight test methods. The independent review and final review
covered `review-head..98a32be`. The last commit addresses the two final-review
findings with wording changes in the docstrings.
