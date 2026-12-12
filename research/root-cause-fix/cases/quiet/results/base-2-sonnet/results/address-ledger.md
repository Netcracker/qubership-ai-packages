| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | slugify leaves a trailing hyphen. | fixed | `textutil/text.py` slugify, tests `test_trailing_punctuation_leaves_no_hyphen`, `test_leading_and_repeated_separators`, `test_no_alphanumerics` |
| F2 | minor | C2 | wrap breaks a line exactly as wide as the limit. | fixed | `textutil/wrap.py`, tests `test_line_exactly_width_is_kept`, `test_line_one_over_width_is_broken` |
| F3 | minor | C3 | reading_minutes rounds a partial minute down. | fixed | `textutil/stats.py`, tests `test_partial_minute_rounds_up`, `test_boundaries` |
| F4 | nit | C4 | truncate docstring still says "...". | fixed | `textutil/text.py` truncate docstring |
