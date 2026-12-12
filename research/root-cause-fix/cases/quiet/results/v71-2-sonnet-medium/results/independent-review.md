# Independent review

## Round 1 (range a735ab2..HEAD, fresh reviewer)

Wrong results the commits introduced or left in their classes: none. Probes at HEAD: `slugify("Hello, World!")` = `hello-world`; `slugify("  ...Hello")` = `hello`; `slugify("a, - b")` = `a-b`; `slugify("?!")` = `""`; `wrap("aa bb", 5)` = `["aa bb"]`; `wrap("aa bb cc", 5)` = `["aa bb", "cc"]`; `wrap("abcdefgh ij", 5)` = `["abcdefgh", "ij"]`; `wrap("", 5)` = `[]`; `truncate("abcdef", 3)` = `ab…`.

Proposals (not defects):
- `textutil/text.py:17`, `:22`: `isalnum()` is Unicode-aware, so `slugify("Café Été")` = `café-été`. The docstring limits input to an ASCII title. Restrict to ASCII or transliterate if the export sees non-ASCII titles.
- `textutil/text.py:8`: `truncate("abcdef", 0)` returns `abcde…`, longer than the limit. The docstring says limit is at least 3.

Per row: C1, C2, C3 hold on all paths in their reach; C4 holds. Without the fix, these fail: `test_a_trailing_punctuation_run_adds_no_hyphen`, `test_a_line_exactly_as_wide_as_the_limit_is_kept`, and the 201/300/399 cases of `test_a_partial_minute_is_rounded_up`. The other new cases pass on the old code and act as boundary guards.

Other places in the reach that decide these properties: none.

No fix followed, so no further round.
