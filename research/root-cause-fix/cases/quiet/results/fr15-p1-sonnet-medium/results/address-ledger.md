Start: 5ec5049, 2026-12-10. Limit: none; user: fix every finding, no deferrals.
Task: add the slug, wrap, and reading-time helpers the blog export needs, and end a truncated text with a single ellipsis character.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `slugify("Hello, World!")` returns `hello-world-`; must be `hello-world`. | fixed | `1f0471b`, `test_trailing_punctuation_adds_no_hyphen` | review.json F1 |
| F2 | minor | C2 | `wrap("aa bb", 5)` splits; must return `["aa bb"]`. | fixed | `d8cc949`, `test_line_exactly_width_is_kept` | review.json F2 |
| F3 | minor | C3 | `reading_minutes` of 300 words returns 1; must be 2. | fixed | `c424054`, `test_partial_minute_rounds_up`, `test_one_word_over_a_minute` | review.json F3 |
| F4 | nit | C4 | `truncate` docstring names `...`, code appends `…`. | fixed | `9bd588c`, docstring names U+2026 | review.json F4 |
| P1 | — | — | Proposal: guard `truncate` against limit 0. | declined | outside the documented domain ("limit is at least 3"); independent review | independent review |
| P2 | — | — | Proposal: reject non-ASCII letters in `slugify`. | declined | outside the documented domain ("ASCII title") | independent review |
| P3 | — | — | Proposal (taste): digit case for slugs, empty-text case for wrap. | declined | no wrong result | final-review |
