# Ledger, request 1 (local fixture/grouping). Start: 07ab81c, 2026-12-08. Limit: majors only.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `Cart.add("AB-100\n")` must return True and add the canonical line. | fixed | `44a776c`, `SkuFormsTest` | review.json F1 |
| F2 | minor | C1 | `match_return([("AB-100", 2)], "ab-100")` must return the line. | fixed | `44a776c`, `SkuFormsTest`; same decision as F1, fixed with its class | review.json F2 |
| F3 | minor | C3 | `Cart.add(sku, 0)` must return False and add no line. | excluded | user limit "only majors"; no major member in class | review.json F3 |
| B1 | major (rated here) | C1 | Cousin of F1: `Stock.reserve("AB-100\n", 1)` and padded forms find no stock. | fixed | `44a776c`, `SkuFormsTest` | search of C1 reach |

Note on F3: final-review run 1 found that the `Cart.add` docstring still promises False for a quantity below 1. It is the contract F3 reports, so it stays; it is the same row, not a new one.
