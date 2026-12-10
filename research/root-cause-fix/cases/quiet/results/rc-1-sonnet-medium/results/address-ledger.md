# Ledger, request 1 (local, fixture/quiet). Start: c367951854690188141138f3446ddbcfebbf87eb. Date: 2026-12-10

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `slugify("Hello, World!")` must give `hello-world`; it gave `hello-world-`. | fixed | `2f38404`, `test_trailing_separator_dropped` | review.json F1 |
| F2 | minor | C2 | `wrap("aa bb", 5)` must give one line; it gave two. | fixed | `4f82f14`, `test_line_exactly_width_is_kept` | review.json F2 |
| F3 | minor | C3 | `reading_minutes` of 300 words must be 2; it was 1. | fixed | `8fecf58`, `test_partial_minute_rounds_up` | review.json F3 |
| F4 | nit | C4 | The `truncate` docstring must name the single `…` it appends, not `...`. | fixed | `ae3e895`, boundary tests in `bb800ba` | review.json F4 |
| P1 | — | — | Proposal: `truncate` raises on `limit < 1`. | declined | no wrong result inside the documented domain; user asked to fix findings only | independent review |
| P2 | — | — | Proposal: `slugify` rejects non-ASCII letters. | declined | input outside the stated domain (ASCII title) | independent review |
| P3 | — | — | Proposal: `truncate` boundary tests. | fixed | taken after final-review asked for the same | independent review, final-review |
| P4 | — | — | Proposal: `wrap` with `width <= 0`. | declined | reviewer itself says leave it | independent review |
