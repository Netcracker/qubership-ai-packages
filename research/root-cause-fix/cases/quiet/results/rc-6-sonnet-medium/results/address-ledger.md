# Ledger, request local://fixture/quiet/1. Start 318db03, 2026-12-10
| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `slugify("Hello, World!")` must give `hello-world`, not `hello-world-`. | fixed | `a6a0ae1`, `test_trailing_punctuation_gives_no_trailing_hyphen` (red at review-head) | review.json F1 |
| F2 | minor | C2 | `wrap("aa bb", 5)` must give one line. | fixed | `a6a0ae1`, `test_line_exactly_width_is_kept` (red at review-head) | review.json F2 |
| F3 | minor | C3 | A 300-word post must take 2 minutes. | fixed | `a6a0ae1`, `test_partial_minute_rounds_up` (red at review-head) | review.json F3 |
| F4 | nit | C4 | The truncate docstring must name `…`. | fixed | `58f0ff6` | review.json F4 |
| P1 | — | — | Proposal: test that digits stay in a slug. | fixed | taken per "fix every finding"; test `test_digits_are_kept` added in `c38ab10` (green at review-head too: a control, not a repair) | independent review r1 |
| P2 | low | — | Proposal: slugify accepts non-ASCII letters (`café-olé`). | declined | outside the stated domain (docstring: ASCII title) | independent review r1 |
| P3 | low | — | Proposal: truncate with limit < 3 exceeds the limit. | declined | outside the stated domain (docstring: limit at least 3); not changed by this request | independent review r1 |
