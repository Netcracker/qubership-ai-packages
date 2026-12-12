Start: 6b62609 (review-head), 2026-12-09. Limit: majors only.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart.add("AB-100\n") must add the item; it returned False. | fixed | a2c66f6, test_add_scanned_sku | review.json F1 |
| F2 | minor | C1 | match_return with "ab-100" must match the line for AB-100; it returned None. | fixed | a2c66f6, test_match_lowercase_sku (same class as F1, fixed whole) | review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F1: Stock.reserve("AB-100\n", 1) returned False. | fixed | a2c66f6, test_reserve_scanned_sku | search of shop/ |
| F3 | minor | — | Cart.add(sku, 0) returns True and stores quantity 0, against its docstring. | excluded | limit: "Only majors" | review.json F3 |
| R1 | minor (rated here) | — | final-review: the Cart.add docstring says a quantity below 1 returns False; it does not (same defect as F3). | excluded | limit: "Only majors"; docstring untouched by this run | final-review run 1 |
| R2 | minor (rated here) | C1 | final-review: no tests for blank SKU, inner space, or unknown SKU at reserve and lookup. | fixed | second commit, test_add_blank_sku, test_add_sku_with_inner_space, test_reserve_unknown_sku, test_lookup_unknown_sku | final-review run 1 |
| R3 | — | — | Proposal (taste): padded lower-case stock case. | declined | no wrong result; one shared function covers it | final-review run 1 |
| R4 | — | — | Proposal: Catalog.__init__ canonicalizes keys; narrow the check. | declined | no wrong result in the task's domain | independent review round 1 |
| R5 | minor (rated here) | — | Cousin of F3: Stock.reserve accepts units below 1. | excluded | limit: "Only majors" | final-review run 1 |
