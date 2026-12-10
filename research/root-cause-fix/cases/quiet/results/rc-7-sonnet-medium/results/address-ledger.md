# Ledger, request 1 (local, fixture/quiet). Start 6b000c9548aea3c074d5b20c0875e4e309e8b9a8, 2026-12-10
Limit: none. User: fix every finding; nothing deferred.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `slugify("Hello, World!")` must give `hello-world`; it gives `hello-world-`. | fixed | `e0f931c`, `test_trailing_punctuation_leaves_no_hyphen` | review.json F1 |
| F2 | minor | C2 | `wrap("aa bb", 5)` must give one line; it gives two. | fixed | commit "Keep a line that is exactly as wide", `test_line_exactly_width_is_kept` | review.json F2 |
| F3 | minor | C3 | `reading_minutes` of 300 words must give 2; it gives 1. | fixed | commit "Round a partial minute", `test_partial_minute_rounds_up` | review.json F3 |
| F4 | nit | C4 | The `truncate` docstring says `...`; it appends U+2026. | fixed | commit "Name the ellipsis character" | review.json F4 |
| B1 | — | — | Proposal (independent review): restrict `slugify` to ASCII letters and digits, since `isalnum()` keeps non-ASCII ones (`slugify("Café")` gives `café`). | declined | outside the documented domain ("an ASCII title"); same result at `review-head`; recommended decline, user said to go on without a question | independent review round 1 |
