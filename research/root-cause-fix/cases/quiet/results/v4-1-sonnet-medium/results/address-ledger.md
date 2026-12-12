# Ledger, request 1 (local, fixture/quiet). Start 2510753, 2026-12-08
Limit: none. User: fix every finding; nothing deferred.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `slugify("Hello, World!")` returns `hello-world-`; it must return `hello-world`. | fixed | `6d4c4d1`, `test_trailing_punctuation_leaves_no_hyphen` | review.json F1 |
| F2 | minor | C2 | `wrap("aa bb", 5)` splits a line exactly 5 wide; it must stay whole. | fixed | `d6dccca`, `test_line_exactly_width_is_kept` | review.json F2 |
| F3 | minor | C3 | `reading_minutes` of 300 words returns 1; it must return 2. | fixed | `c78d83a`, `test_word_counts_around_minute_boundaries` | review.json F3 |
| F4 | nit | C4 | The `truncate` docstring names `...` but the code appends `…`. | fixed | `ad9cebe`, truncate boundary tests in the next commit | review.json F4 |
