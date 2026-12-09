# Ledger: local://fixture/quiet/1
Start: a735ab2a74e674a5ece1ce527b45b69695ed7e4f (review-head). Date: 2026-12-09.
Limit: none. Task: add slug, wrap, reading-time helpers; end a truncated text with a single ellipsis character.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `slugify("Hello, World!")` must return `hello-world`; it returns `hello-world-` (any title ending in a non-alphanumeric run). | fixed | `0fc2413`, `SlugifyTest` trailing-run test | review.json F1 |
| F2 | minor | C2 | `wrap("aa bb", 5)` must return `["aa bb"]` (line exactly `width` long); it returns two lines. | fixed | `1925887`, `test_a_line_exactly_as_wide_as_the_limit_is_kept` | review.json F2 |
| F3 | minor | C3 | `reading_minutes` of a 300-word post must be 2 (rounded up, per its docstring); it returns 1. | fixed | `23dfbda`, `test_a_partial_minute_is_rounded_up` | review.json F3 |
| F4 | nit | C4 | The `truncate` docstring names `...`; the function appends the single character `…`. | fixed | `7977975` | review.json F4 |
| P1 | — | — | Proposal (independent review): restrict `slugify` to ASCII letters and digits. | declined | outside the documented domain ("ASCII title"); no wrong result | independent review round 1 |
| P2 | — | — | Proposal (independent review): `truncate` raises for `limit` below 3. | declined | outside the documented domain ("limit is at least 3"); no wrong result | independent review round 1 |
