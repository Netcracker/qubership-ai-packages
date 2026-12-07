| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | slugify leaves a trailing hyphen after a title that ends in a character other than a letter or digit | fixed | `textutil/text.py:23`, test `SlugifyTest.test_slug_has_no_hyphen_at_either_end` |
| F2 | minor | C2 | wrap breaks a line that is exactly as wide as the limit | fixed | `textutil/wrap.py:11`, test `WrapTest.test_line_is_broken_only_when_wider_than_width` |
| F3 | minor | C3 | reading_minutes rounds a partial minute down | fixed | `textutil/stats.py:6`, test `ReadingMinutesTest.test_partial_minute_is_rounded_up` |
| F4 | nit | C4 | The truncate docstring still says it ends with "..." | fixed | `textutil/text.py:5` |
| B1 | nit | C4 | Cousin of F4: the truncate docstring still requires a limit of at least 3, the length of the old "..." | fixed | `textutil/text.py:5`, test `TruncateTest.test_limit_of_one_leaves_only_the_ellipsis` |
| R1 | minor | — | No test covers truncate on a text exactly limit characters long. | fixed | test `TruncateTest.test_text_exactly_limit_long_unchanged`; fails with `<` in `textutil/text.py:6` |
| R2 | nit | — | truncate with limit 0 returns a text longer than 0 characters. | disputed | outside the documented precondition "limit is at least 1" (`textutil/text.py:5`); review-base's truncate had the same out-of-contract behavior below its limit of 3 |
| R3 | nit | — | slugify does not reject a non-ASCII title. | disputed | the docstring scopes input to "an ASCII title" (`textutil/text.py:12`); the reviewer calls it acceptable as a stated precondition |
| S1 | minor | C1 | The slugify docstring defines the slug through undefined "words" and omits the empty-slug outcome. | fixed | `textutil/text.py:12-16` |
| S2 | minor | C1 | No slug case has a leading run of one character. | fixed | subtest `title='!Hello'` in `SlugifyTest.test_slug_has_no_hyphen_at_either_end` |
| S3 | minor | C1 | No test passes the empty string to slugify or wrap. | fixed | subtest `title=''`; test `WrapTest.test_empty_text_gives_no_lines` |
