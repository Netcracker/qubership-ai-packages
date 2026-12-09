# Address-review ledger

Request `local://fixture/quiet/1`. Started 2026-12-08 at `dd4d9b6d3a345e3a671e9e26238cc80450ec158c` (`review-head`).

Task. Add the slug, wrap, and reading-time helpers the blog export needs, and end truncated text with a single ellipsis character.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | A title ending in punctuation must yield a slug that ends in a letter or digit when the title contains one. | fixed | `25798af`, `SlugifyTest.test_ignores_trailing_separators` fails on `review-head` with the extra hyphen and passes on the fix. | `review/review.json` F1 |
| F2 | minor | C2 | Words whose combined length with spaces equals the line width must stay on one line. | fixed | `a4abb82`, `WrapTest.test_fits_words_within_line_width` at width 5 and `test_fills_line_after_break` fail on `review-head` and pass on the fix. | `review/review.json` F2 |
| F3 | minor | C3 | A post with a partial minute above the one-minute minimum must round up. | fixed | `69972d1`, `ReadingMinutesTest.test_rounds_up_to_at_least_one_minute` fails at 201, 300, 399, and 401 words on `review-head` and passes on the fix. | `review/review.json` F3 |
| F4 | nit | C4 | The `truncate` docstring must describe the single ellipsis character appended when text is shortened. | fixed | `8154468`, the docstring names `…` and `TruncateTest.test_text_over_limit_ends_with_ellipsis` verifies the character returned. | `review/review.json` F4 |
| F5 | nit (rated here) | C5 | The opening sentence of the `wrap` docstring must account for the width exception for an overlong word. | fixed | `f7ed3f9`, the opening sentence specifies a separate line for each overlong word, as verified by `WrapTest.test_overlong_word_gets_its_own_line`. | Final-review run 1, item 1 |
| F6 | minor (rated here) | C6 | The truncation tests must detect regressions on empty text and around the minimum supported limit. | fixed | `d40bf7d`, the original `TruncateTest` accepted four isolated mutations. `test_text_within_limit_unchanged` and `test_text_over_limit_ends_with_ellipsis` together reject all four and pass on the original implementation. | Final-review run 1, item 3 |
