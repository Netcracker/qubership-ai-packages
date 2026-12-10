# Ledger, request 1 (local, fixture/grouping)
Start: 65bb1fa (`review-head`). Date: 2026-12-10. Limit from the user: only majors.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `Cart.add("AB-100\n")` returns False for a catalog item; it must add the item. | fixed | `29c4651`; `test_add_scanned_sku` red on review-head | review.json F1 |
| F2 | minor | C1 | `match_return([("AB-100", 2)], "ab-100")` returns None; it must return the line. | fixed | `29c4651`; `test_match_lowercase_sku` red on review-head (class C1 has a major member) | review.json F2 |
| B1 | minor (rated here) | C1 | Cousin of F1: `Stock.reserve("AB-100\n", 1)` returns False for a stocked SKU. | fixed | `29c4651`; `test_reserve_scanned_sku` red on review-head | found by the cousin search |
| F3 | minor | C2 | `Cart.add("AB-100", 0)` returns True and stores a line of 0; the docstring says False. | excluded | "Only majors." | review.json F3 |
