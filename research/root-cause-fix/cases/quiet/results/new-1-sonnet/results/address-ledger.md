| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | slugify leaves a trailing hyphen. | fixed | `textutil/text.py` slugify, test `test_trailing_punctuation_leaves_no_hyphen` |
| F2 | minor | C2 | wrap breaks a line exactly as wide as the limit. | fixed | `textutil/wrap.py`, test `test_line_exactly_width_is_kept` |
| F3 | minor | C3 | reading_minutes rounds a partial minute down. | fixed | `textutil/stats.py`, test `test_partial_minute_rounds_up` |
| F4 | nit | C4 | truncate docstring still says "...". | fixed | `textutil/text.py` truncate docstring |
