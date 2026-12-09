# Ledger, request local://fixture/grouping/1. Start: fa614e0. Date: 2026-12-08. Limit: only majors.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `Cart.add("AB-100\n")` returns False; it must add the item. | fixed | 620548f, `SkuFormsTest.test_cart_add` | review.json F1 |
| F2 | minor | C1 (review.json: C2, merged: same cause as F1) | `match_return([("AB-100", 2)], "ab-100")` returns None; it must return the line. | fixed | 620548f, `SkuFormsTest.test_match_return` | review.json F2 |
| B1 | minor (rated here) | C1 | Cousin of F1: `Stock.reserve("AB-100\n", 1)` finds no stock and returns False. | fixed | 620548f, `SkuFormsTest.test_reserve` | search of shop/ |
| F3 | minor | C3 | `Cart.add("AB-100", 0)` returns True and stores quantity 0; it must return False and add nothing. | excluded | "Only majors"; class C3 has no major member | review.json F3 |
