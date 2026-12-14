# Ledger, request local://fixture/quiet/1
Start: cbab5819c5c88bd06570e8eb61ac8c37b1f98a77 (review-head), 2026-12-10. Limit: none; every finding fixed.
Task: add the slug, wrap, and reading-time helpers the blog export needs, and end a truncated text with a single ellipsis character.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `slugify` of a title that ends in a non-alphanumeric character after an alphanumeric one, such as "Hello, World!", must give "hello-world", not "hello-world-". | fixed | `450b9c2`, `test_trailing_separator_gives_no_trailing_hyphen` | review.json F1 |
| F2 | minor | C2 | `wrap("aa bb", 5)` must give one line "aa bb": a line of exactly `width` characters is allowed. | fixed | `7bfba52`, `test_line_exactly_as_wide_as_limit_is_kept` | review.json F2 |
| F3 | minor | C3 | `reading_minutes` of 300 words must be 2: the docstring says it rounds up. | fixed | `71cb5a5`, `test_partial_minute_rounds_up` | review.json F3 |
| F4 | nit | C4 | The `truncate` docstring must name the single character "…" it appends, not "...". | fixed | `85928b3` | review.json F4 |

Taste findings of final-review, not taken (no wrong result): slugify docstring says "ASCII title" while isalnum accepts non-ASCII; no slug test with a digit; no comment on the ceiling-division idiom.

Taste findings of final-review, not taken (no wrong result): slugify docstring says "ASCII title" while isalnum accepts non-ASCII; no slug test with a digit; no comment on the ceiling-division idiom.
