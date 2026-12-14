| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | slugify leaves a trailing hyphen. | fixed | `textutil/text.py` slugify, tests `test_trailing_punctuation_leaves_no_hyphen`, `test_inner_punctuation_is_one_hyphen`, `test_no_letters_or_digits_gives_empty_slug` |
| F2 | minor | C2 | wrap breaks a line exactly as wide as the limit. | fixed | `textutil/wrap.py` wrap, tests `test_line_exactly_width_is_kept`, `test_line_one_over_width_is_broken` |
| F3 | minor | C3 | reading_minutes rounds a partial minute down. | fixed | `textutil/stats.py`, test `test_partial_minute_rounds_up` |
| F4 | nit | C4 | The truncate docstring still says "...". | fixed | `textutil/text.py` truncate docstring; no test, a docstring has no behavior |
| R1 | minor | C4 | The truncate docstring still says the limit is at least 3. | fixed | `textutil/text.py` truncate docstring says 1 |
| R2 | minor | — | No test for truncate at len == limit and len == limit + 1. | fixed | tests `test_text_exactly_limit_unchanged`, `test_text_one_over_limit_cut`, `test_limit_one_gives_only_the_ellipsis` |
| S1 | minor | C1 | slugify tests miss leading separators, digits, existing hyphens. | fixed | tests `test_leading_inner_and_trailing_separators_combined`, `test_digits_and_existing_hyphens_are_kept_between_runs` |
| S2 | minor | C2 | wrap tests miss single word at width and empty text. | fixed | tests `test_single_word_exactly_width_is_one_line`, `test_empty_or_blank_text_gives_no_lines` |
