# Address review: fixture/quiet #1

- Platform: local
- Date: 2026-12-11
- Start: `4cedaf12bf8438b9aa0c8bc1bfa38561f45fe7b4` (`review-head`)
- Task: Add the slug, wrap, and reading-time helpers the blog export needs, and end truncated text with a single ellipsis character.
- Source: `review/review.json`. There are no platform reviews or threads.

| ID | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `slugify("Hello, World!")` leaves a hyphen after the last word. The documented hyphens belong only between words. | fixed | `881cf47`; `test_trailing_punctuation_does_not_add_hyphen` and `test_single_word_ignores_trailing_separators` fail at `review-head` and pass on the fix. | `review/review.json` F1 |
| F2 | minor | C2 | `wrap("aa bb", 5)` splits two words whose joined length is permitted by the width limit. | fixed | `3af8c22`; `test_joined_words_at_width_stay_together` fails at `review-head` and passes on the fix. | `review/review.json` F2 |
| F3 | minor | C3 | `reading_minutes` estimates one minute for 300 words instead of rounding up to two. | fixed | `e2b147f`; `test_partial_minute_rounds_up` fails at `review-head` and passes on the fix, as do the 201-, 399-, and 401-word regressions. | `review/review.json` F3 |
| F4 | nit | C4 | The `truncate` docstring still describes three periods instead of the single ellipsis the function appends. | fixed | `49c496e`; `truncate.__doc__` now names `…`, `truncate("abcdef", 4)` returns `"abc…"` at both revisions, and `test_long_text_cut` stays green. | `review/review.json` F4 |
| FR1 | minor (rated here) | C4 | The `truncate` summary alone does not tell callers what happens when text fits, or that cut text ends in an ellipsis. | fixed | `225f715`; `textutil/text.py:5` states both return outcomes and the function body is unchanged. | Final review run 1 FR1 |
| FR2 | minor (rated here) | C5 | The `wrap` summary alone promises that every line meets the width limit, although an overlong word gets its own line. | fixed | `225f715`; `textutil/wrap.py:5` states the exception and `test_overlong_word_gets_its_own_line` still passes. | Final review run 1 FR2 |
| FR3 | minor (rated here) | C6 | Reading-time tests cannot detect a regression to splitting only on literal spaces. | fixed | `be6cc21`; `test_tabs_and_newlines_separate_words` fails with `split(" ")` and passes on the unmodified helper. | Final review run 1 FR3 |
| FR4 | minor (rated here) | C7 | Wrap tests cannot detect a regression that returns one blank line only for an empty string. | fixed | `9edc577`; `test_empty_text_has_no_lines` detects the empty-only blank-line mutation and passes on the unmodified helper. | Final review run 1 FR4 |
| FR5 | minor (rated here) | C8 | Truncation tests omit empty input and the lengths at and beside the minimum limit, including the exact-fit case that distinguishes `<` from `<=`. | fixed | `797a560`; four tests cover lengths 0, 2, 3, and 4 at limit 3. `test_text_at_minimum_limit_unchanged` detects the strict cutoff mutation and passes on the unmodified helper. | Final review run 1 FR5 |
