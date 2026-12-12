# Plan, request 1

## C1: slug ends with a hyphen
**Rule.** A slug starts and ends with a letter or digit and has single hyphens between words.
**Findings.** F1.
**Change.** `slugify` pops trailing hyphens before joining. `removes_cause` (leading ones were already avoided by `out and`).
**Layer.** `slugify` is the only place computing a slug.
**Cousins.** Searched `textutil/` and README for other slug or hyphen logic: none.
**Axes.** Where the separator run sits: leading, inner, trailing, whole title.
**Tests.** `test_trailing_separator_dropped` (F1), `test_trailing_separator_run_dropped`, `test_leading_separator_dropped`, `test_inner_run_stays_one_hyphen`, `test_only_separators_gives_empty_slug`.
**Boundary.** A fix that stripped every hyphen would break "hello-world"; control `test_words`, `test_inner_run_stays_one_hyphen`.
**Results.** Before: 2 failures (trailing). After: pass.

## C2: line exactly width is broken
**Rule.** A line of words is kept whole when its length is at most `width`.
**Findings.** F2.
**Change.** `<` to `<=` in `wrap`. `removes_cause`.
**Layer.** `wrap`, the only wrapper.
**Cousins.** None in `textutil/`.
**Axes.** Length against width: under, equal, one over; two or three words; word longer than width.
**Tests.** `test_line_exactly_width_is_kept` (F2), `test_three_words_exactly_width`, `test_line_one_over_width_is_broken`, `test_long_word_gets_own_line`, existing `test_breaks_between_words`.
**Boundary.** One over the width still breaks (`test_line_one_over_width_is_broken`).
**Results.** Before: 2 failures. After: pass.

## C3: partial minute rounds down
**Rule.** Reading time is the word count over 200, rounded up, at least 1.
**Findings.** F3.
**Change.** Ceiling division. `removes_cause`.
**Layer.** `reading_minutes`.
**Cousins.** None.
**Axes.** Word count: 0, 1, a multiple of 200, one over, partial.
**Tests.** `test_partial_minute_rounds_up` (F3), `test_one_word_over_a_minute_rounds_up`, `test_exactly_one_minute`, `test_short_post_is_one_minute`, `test_empty_post_is_one_minute`.
**Boundary.** Exactly 200 words stays 1.
**Results.** Before: 2 failures. After: pass.

## C4: truncate docstring (wording-only)
**Rule.** Every comment describing `truncate` states the behavior after the change.
**Findings.** F4.
**Places.** `textutil/text.py` docstring; searched README and tests: no other mention. Also corrected "limit is at least 3" to 1, since the one-character ellipsis makes any limit of 1 or more valid.

No check: each class has one member.
Axes (added after final-review): text length against limit (under, equal, one over); limit 1. Tests: `test_text_exactly_limit_unchanged`, `test_text_one_over_limit_cut`, `test_limit_one_gives_only_the_ellipsis`, existing `test_long_text_cut`. The docstring contract "limit is at least 1" follows from the one-character ellipsis (the old "at least 3" matched "...").
