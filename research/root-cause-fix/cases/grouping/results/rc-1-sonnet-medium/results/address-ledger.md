Start: 3b0c399bae12da795077086eb2a644f72fe652db, 2026-12-10. Limit: only majors. Baseline at start: 12 tests pass.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `Cart.add("AB-100\n")` returns False; it must add the item. | fixed | `ab20313`, tests/test_sku_forms.py (15 subtests red at review-head) | review.json F1 |
| F2 | minor | C1 | `match_return([("AB-100", 2)], "ab-100")` returns None; it must return the line. In C1 with F1, so fixed whole. | fixed | `ab20313`, tests/test_sku_forms.py (15 subtests red at review-head) | review.json F2 |
| B1 | minor (rated here) | C1 | Cousin of F1: `Stock.reserve("AB-100\n", 1)` returns False. | fixed | `ab20313`, tests/test_sku_forms.py (15 subtests red at review-head) | search of shop/ |
| F3 | minor | C3 | `Cart.add("AB-100", 0)` returns True and stores quantity 0; the docstring says False. | excluded | "Only majors" | review.json F3 |
