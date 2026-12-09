| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | slugify leaves a trailing hyphen after a title that ends in a character other than a letter or digit | fixed | `textutil/text.py` `slugify` emits a separator only before a following letter or digit; test `SlugifyTest.test_no_hyphen_at_either_end` |
| F2 | minor | C2 | wrap breaks a line that is exactly as wide as the limit | fixed | `textutil/wrap.py:11` compares with `<=`; test `WrapTest.test_line_fits_up_to_width_inclusive` |
| F3 | minor | C3 | reading_minutes rounds a partial minute down | fixed | `textutil/stats.py:6` uses ceiling division; test `ReadingMinutesTest.test_partial_minute_rounds_up` |
| F4 | nit | C4 | The truncate docstring still says it ends with "..." | fixed | `textutil/text.py:5` names "…" |
| B1 | nit | C4 | Cousin of F4: the truncate docstring still says limit is at least 3, a precondition of the three-character suffix; the one-character suffix needs at least 1. | fixed | `textutil/text.py:5` says "limit is at least 1" |
| R1 | minor | C5 | Independent review: truncate's cut path has one test; the new one-character suffix and "limit is at least 1" boundaries are untested. | fixed | test `TruncateTest.test_cut_ends_with_one_ellipsis_within_limit` (length equal to limit, limit + 1, limit 1) |
| R2 | nit | C2 | Independent review: no wrap case fills a later line exactly. | fixed | row `("aaaaa bb cc", 5)` in `WrapTest.test_line_fits_up_to_width_inclusive` |
| V1 | minor | C1 | Final review: C1's tests lack a title that starts with one punctuation character, and a leading run with one trailing punctuation character. | fixed | rows `"!Hello World"`, `"!Hello World!"`, `"...Hello World!"` in `SlugifyTest.test_no_hyphen_at_either_end` |
| V2 | minor | C2 | Final review: no later-line case one under or one over the width. | fixed | rows `("aaaaa bb c", 5)`, `("aaaaa bb ccc", 5)` in `WrapTest.test_line_fits_up_to_width_inclusive` |
| V3 | minor | C6 | Final review: the slugify docstring says "words"; the code joins runs of letters and digits (`"don't"` gives `don-t`). | fixed | `textutil/text.py:12-16` docstring states runs of letters and digits, no hyphen at either end |
| V4 | minor | — | Final review: the commit message of e472095 does not mention the truncate change. | fixed | the fix commit's message describes the truncate change; e472095 is left as reviewed, since rewording it rewrites the history the review and `review-head` point at |
| V5 | minor | C1, C2 | Final review: no empty-input row for slugify or wrap. | fixed | rows `("", "")` and `("", 5, [])` |
