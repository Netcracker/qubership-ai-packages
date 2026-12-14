| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | slugify leaves a trailing hyphen after a title that ends in a character other than a letter or digit | fixed | `textutil/text.py` `slugify` joins the runs of letters and digits with `-`; test `SlugifyTest.test_hyphens_only_between_words` |
| F2 | minor | C2 | wrap breaks a line that is exactly as wide as the limit | fixed | `textutil/wrap.py:11` compares with `<=`; test `WrapTest.test_line_up_to_width_is_kept_whole` |
| F3 | minor | C3 | reading_minutes rounds a partial minute down | fixed | `textutil/stats.py:6` divides rounding up; test `ReadingMinutesTest.test_rounds_up_to_whole_minutes_at_least_one` |
| F4 | nit | C4 | The truncate docstring still says it ends with "..." | fixed | `textutil/text.py:5` names `…` |
| B1 | nit | C4 | Cousin of F4: the truncate docstring still says limit is at least 3, a bound that held for "..." and is now 1. | fixed | `textutil/text.py:5`; test `TruncateTest.test_limit_of_one_leaves_only_the_ellipsis` |
| B2 | minor | C4 | Cousin of F4 (from final-review): truncate's cut, changed to a single ellipsis, had no test at a text as long as the limit or one past it. | fixed | tests `TruncateTest.test_text_as_long_as_limit_unchanged`, `test_text_one_past_limit_cut` |
| B3 | minor | C1 | Cousin of F1 (from final-review): the slugify docstring says "words", but the slug is built from runs of letters and digits (`Don't` gives `don-t`). | fixed | `textutil/text.py:12` |
