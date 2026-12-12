Start: 4b6e09e, 2026-12-09. Limit: only majors.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart.add("AB-100\n") must add the item; it returns False. | fixed | `a6c5271`, tests/test_sku_forms.py (red in results/tests-before.txt) | review.json F1 |
| F2 | minor | C1 | match_return with "ab-100" must match the line "AB-100"; it returns None. Same decision as F1, fixed with the class. | fixed | `a6c5271`, tests/test_sku_forms.py (red in results/tests-before.txt) | review.json F2 |
| B1 | minor (rated here) | C1 | Cousin of F1: Stock.reserve("AB-100\n") finds no level and returns False. | fixed | `a6c5271`, tests/test_sku_forms.py (red in results/tests-before.txt) | search of shop/ |
| F3 | minor | C3 | Cart.add(sku, 0) returns True and stores quantity 0. | excluded | "Only majors"; different cause (quantity validation) | review.json F3 |
| B2 | minor (rated here) | C3 | Cousin of F3: the Cart.add docstring says a quantity below 1 returns False, and the code does not. | excluded | "Only majors"; same cause as F3 | final-review run 1 |
