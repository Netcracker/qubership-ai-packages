# Address review ledger

Start: 245995149d12987a3cde1c66a2f3962690334fd7  
Date: 2026-12-10  
Request: local fixture/grouping 1

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart must accept a scanner SKU with a trailing newline. | fixed | 48222fc; `test_sku_variants_match_on_every_path` fails before and passes after. | review.json F1 |
| F2 | minor | C1 | Returns must match a lowercase SKU to its canonical order line. | fixed | 48222fc; `test_sku_variants_match_on_every_path` fails before and passes after. | review.json F2 |
| F3 | minor | C2 | Cart quantities below 1 must add nothing and return false. | excluded | Separate cause; user said "Only majors". `Cart.add` has no quantity guard. | review.json F3; final review run 1 |
| B1 | major (rated here) | C1 | Cousin of F1: stock reservation must accept a scanner SKU with a trailing newline. | fixed | 48222fc; `test_sku_variants_match_on_every_path` fails before and passes after. | cousin search |
| F4 | major (rated here) | C3 | The cross-path check omits empty input. | fixed | 3f521b5; empty input is tested on all four paths and passes before and after. | final review run 1 |
| F5 | minor (rated here) | C4 | Boolean assertions do not show both operands on failure. | fixed | 3f521b5; before output shows expected and actual values for cart and stock. | final review run 1 |
| F6 | — | — | Proposal: move the cross-path check into the individual unit test files. | declined | No wrong result requires splitting the shared rule check; user said "Only majors". | final review run 1 |
