| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | slugify leaves a trailing hyphen after a title that ends in a character other than a letter or digit | fixed | `textutil/text.py` `slugify`, test `SlugifyTest.test_separators_never_reach_the_ends` |
| F2 | minor | C2 | wrap breaks a line that is exactly as wide as the limit | fixed | `textutil/wrap.py:11`, test `WrapTest.test_line_length_against_width` |
| F3 | minor | C3 | reading_minutes rounds a partial minute down | fixed | `textutil/stats.py:6`, test `ReadingMinutesTest.test_partial_minute_rounds_up` |
| F4 | nit | C4 | The truncate docstring still says it ends with "..." | fixed | `textutil/text.py:5` docstring |
| B1 | minor | C4 | Final-review: no test covers the limit of 1 that the truncate docstring now states, or a text exactly as long as the limit. | fixed | test `TruncateTest.test_length_against_limit` |
