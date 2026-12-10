# Ledger, request local://fixture/grouping/1
Start: 19a3ace7b0292378b1f11d98c0137ac42a9d3473 (review-head), 2026-12-10. Limit: only majors.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | `Cart.add("AB-100\n")` must add the item; it returns False. | fixed | `5053e93`; `tests/test_sku.py`, `tests/test_cart.py`, check `tests/test_sku_owner.py` | review.json F1 |
| F2 | minor | C1 | `match_return([("AB-100", 2)], "ab-100")` must return the line; it returns None. Same cause as F1, fixed with the class. | fixed | `5053e93`; `tests/test_sku.py` | review.json F2 |
| B1 | minor (rated here) | C1 | Cousin of F1: `Stock.reserve("AB-100\n", 1)` finds no stock and returns False. | fixed | `5053e93`; `tests/test_sku.py` | cousin search |
| F3 | minor | C2 | `Cart.add("AB-100", 0)` returns True and stores quantity 0. | excluded | user limit "only majors"; no member of C2 is major | review.json F3 |
| P1 | — | — | Proposal (independent review): make `canonical_sku` raise a clear error on non-string input. | declined | no wrong result; same AttributeError as before; user asked for majors only | independent review round 1 |
| P2 | — | — | Proposal (independent review): canonicalize keys inside `Catalog` and `Stock`. | declined | documented contract is canonical keys; no staff/scanner path reaches them | independent review round 1 |
