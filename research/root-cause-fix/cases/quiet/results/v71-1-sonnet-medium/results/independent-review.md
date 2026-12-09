# Independent review, round 1 (range 9e96c9b..HEAD at a831462/4453496)

Wrong results introduced or left in the classes: none.

Proposals (not defects):
- `textutil/text.py` `truncate`: `limit` below 3 is outside the documented contract. `truncate("abcdef", 0)` returns `"abcde…"`, longer than the limit. "At least 3" is left over from the `"..."` version.
- `textutil/text.py` `slugify`: `isalnum()` accepts non-ASCII letters, so `slugify("Café")` returns `"café"`. The docstring limits input to ASCII titles.

Rule holds on all paths, and the tests fail without the fix:
- F1: `rstrip("-")` sits at the single return of `slugify`. `test_trailing_punctuation_leaves_no_hyphen` and `test_trailing_space_leaves_no_hyphen` fail at 9e96c9b; the other slug tests are controls.
- F2: `<=` is the only width comparison. `test_line_exactly_as_wide_as_the_limit_is_kept` fails at 9e96c9b; one-over and overlong-word tests are controls.
- F3: `-(-n//200)` inside `max(1, ...)` is the only computation. 300-word and 401-word tests fail at 9e96c9b; the rest are controls.
- F4: docstring only, no test can fail on it.

Other places in textutil/ that decide the same property: none.
