| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | slugify leaves a trailing hyphen after a title that ends in a character other than a letter or digit | fixed | `textutil/text.py` `slugify` writes a hyphen only before the next letter or digit; test `SlugifyTest.test_separators_by_position` |
| F2 | minor | C2 | wrap breaks a line that is exactly as wide as the limit | fixed | `textutil/wrap.py:11` compares with `<=`; test `WrapTest.test_line_length_against_width` |
| F3 | minor | C3 | reading_minutes rounds a partial minute down | fixed | `textutil/stats.py:6` divides rounding up; test `ReadingMinutesTest.test_partial_minute_rounds_up` |
| F4 | nit | C4 | The truncate docstring still says it ends with "..." | fixed | `textutil/text.py:5` names "…" and the minimum limit 1; tests `test_docstring_names_appended_character`, `test_smallest_limit_keeps_only_ellipsis`, `test_text_as_long_as_limit_unchanged` |
