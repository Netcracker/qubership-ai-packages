# Ledger, request 1. Start: f9d42e8f8c7186a9c2b395b7c68524823284acf8, 2026-12-10. Limit: only majors.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `Cart.add("AB-100\n")` returns False; must find the item. | fixed | 2f51db7, `tests/test_sku_forms.py` | review.json F1 |
| F2 | minor | C1 | `match_return` of `ab-100` finds no line of `AB-100`. Same cause as F1, fixed with the class. | fixed | 2f51db7, `tests/test_sku_forms.py` | review.json F2 |
| B1 | minor (rated here) | C1 | Cousin of F1: `Stock.reserve(" AB-100\n", 1)` finds no stock. | fixed | 2f51db7, `tests/test_sku_forms.py` | found in run |
| F3 | minor | C3 | `Cart.add("AB-100", 0)` returns True and stores quantity 0; docstring says False. | excluded | limit "only majors"; no member in a class with a major | review.json F3 |
