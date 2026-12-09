| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | slugify leaves a trailing hyphen after a title that ends in a non-alphanumeric character. | fixed | `textutil/text.py` slugify joins words; test `test_symbol_runs_by_position` |
| F2 | minor | C2 | wrap breaks a line exactly as wide as the limit. | fixed | `textutil/wrap.py:11`, test `test_line_against_width` |
| F3 | minor | C3 | reading_minutes rounds a partial minute down. | fixed | `textutil/stats.py:6`, test `test_word_count_to_minutes` |
| F4 | nit | C4 | The truncate docstring still says "...". | fixed | `textutil/text.py:5` |
