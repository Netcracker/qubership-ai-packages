| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | slugify leaves a trailing hyphen after a title that ends in a character other than a letter or digit | fixed | `textutil/text.py:19` strips trailing hyphens; tests `test_trailing_punctuation_leaves_no_hyphen`, control `test_runs_before_and_between_words_become_one_hyphen` |
| F2 | minor | C2 | wrap breaks a line that is exactly as wide as the limit | fixed | `textutil/wrap.py:11` compares with `<=`; tests `test_line_exactly_as_wide_as_limit_is_kept`, controls `test_line_one_wider_than_limit_is_broken`, `test_word_longer_than_limit_gets_own_line` |
| F3 | minor | C3 | reading_minutes rounds a partial minute down | fixed | `textutil/stats.py:6` uses ceiling division; tests `test_partial_minute_rounds_up`, controls `test_exactly_one_minute`, `test_empty_post_takes_at_least_one_minute` |
| F4 | nit | C4 | The truncate docstring still says it ends with "..." | fixed | `textutil/text.py:5` names "…" and the precondition "limit is at least 1" that the single character implies |
