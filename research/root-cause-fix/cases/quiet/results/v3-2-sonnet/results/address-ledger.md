| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | slugify leaves a trailing hyphen. | fixed | `text.py` `rstrip("-")`, test `test_trailing_punctuation_leaves_no_hyphen` |
| F2 | minor | C2 | wrap breaks a line exactly as wide as the limit. | fixed | `wrap.py` `<=`, test `test_line_exactly_width_is_kept` |
| F3 | minor | C3 | reading_minutes rounds a partial minute down. | fixed | `stats.py` ceiling division, test `test_partial_minute_rounds_up` |
| F4 | nit | C4 | The truncate docstring still says "...". | fixed | `text.py` docstring |
| B1 | nit | C4 | Cousin of F4: the truncate docstring says "limit is at least 3", a bound of the old three-character ellipsis. | fixed | now "at least 1", test `test_cut_text_is_exactly_limit_long` |
| R1 | minor | — | Final-review: no test at truncate `len(text) == limit`. | fixed | `test_text_exactly_limit_long_unchanged` |
| R2 | minor | — | Final-review: no test of digits in slugify. | fixed | `test_digits_are_kept` |
| R3 | nit | — | Final-review: slugify keeps non-ASCII letters via isalnum. | disputed | the docstring scopes slugify to ASCII titles; the change did not set out to handle others |
