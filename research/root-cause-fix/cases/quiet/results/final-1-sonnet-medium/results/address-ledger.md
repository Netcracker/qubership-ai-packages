# Address ledger, request local://fixture/quiet/1
Start: `ed958c5` (review-head). Date: 2026-12-09.
Task: add the slug, wrap, and reading-time helpers the blog export needs, and end a truncated text with a single ellipsis character.
Limit: none. User: fix every finding; nothing deferred.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `slugify` of a title that ends in a character other than a letter or digit, after at least one letter or digit, must have no trailing hyphen: `slugify("Hello, World!")` is `hello-world`, not `hello-world-`. | fixed | `41d7f8c`, `test_trailing_punctuation_leaves_no_trailing_hyphen`, `test_trailing_space_leaves_no_trailing_hyphen` | review.json F1 |
| F2 | minor | C2 | `wrap` must keep a line of two or more words that is exactly `width` long whole: `wrap("aa bb", 5)` is `["aa bb"]`. | fixed | `394d562`, `test_line_exactly_width_is_kept_whole` | review.json F2 |
| F3 | minor | C3 | `reading_minutes` must round a partial minute up, as its docstring says: 300 words is 2. | fixed | `dcb0782`, `test_partial_minute_rounds_up`, `test_one_word_over_a_minute_rounds_up` | review.json F3 |
| F4 | nit | C4 | The `truncate` docstring must name the single character `…` it appends. | fixed | `d2b7c3f` | review.json F4 |
| P1 | — | — | Proposal (independent review): `truncate` with a limit of 0 or less could raise `ValueError`. | declined | input outside the documented domain (limit at least 1); not requested | independent review round 1 |
| P2 | — | — | Proposal (independent review): the `slugify` docstring says "ASCII title", but non-ASCII letters pass through `isalnum()`. | declined | input outside the stated domain (ASCII title); predates this run's range | independent review round 1 |
| B1 | minor | C4 | Cousin of F4: the docstring's stated bounds of `truncate` (limit equal to the text length, limit 1) have no test. | fixed | `dad3b0a`, `test_text_exactly_limit_long_is_unchanged`, `test_limit_of_one_leaves_only_the_ellipsis` | final-review run 1 |
