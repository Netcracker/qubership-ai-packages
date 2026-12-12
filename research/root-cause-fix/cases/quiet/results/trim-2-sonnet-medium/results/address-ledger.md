# Ledger, request 1, start 1fa19d9, 2026-12-10
Limit: none. User: fix every finding, nothing deferred.
| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `slugify("Hello, World!")` must return `hello-world`, it returned `hello-world-`. | fixed | commit "Fix trailing slug hyphen…", `SlugifyTest` trailing cases | review.json F1 |
| F2 | minor | C2 | `wrap("aa bb", 5)` must return one line. | fixed | same commit, `test_line_exactly_width_is_kept` | review.json F2 |
| F3 | minor | C3 | `reading_minutes` of 300 words must be 2. | fixed | same commit, `test_partial_minute_rounds_up` | review.json F3 |
| F4 | nit | C4 | The `truncate` docstring must name the single `…` it appends. | fixed | commit "Correct the truncate docstring…" | review.json F4 |
