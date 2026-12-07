| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | slugify leaves a trailing hyphen after a title that ends in a non-alphanumeric character. | fixed | `textutil/text.py` slugify rstrip, test `test_trailing_separators_dropped` |
| F2 | minor | C2 | wrap breaks a line exactly as wide as the limit. | fixed | `textutil/wrap.py` `<=`, test `test_line_exactly_width_is_kept` |
| F3 | minor | C3 | reading_minutes rounds a partial minute down. | fixed | `textutil/stats.py` ceiling division, test `test_partial_minute_rounds_up` |
| F4 | nit | C4 | The truncate docstring still says it ends with "...". | fixed | `textutil/text.py` truncate docstring (ending and limit precondition) |
