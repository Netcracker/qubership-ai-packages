# Ledger, request 1, start 4ba076a, 2026-12-10
| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart.add("AB-100\n") must find the item. | fixed | `f91e845`, tests/test_sku_entry_points.py | review.json F1 |
| F2 | minor | C1 | match_return with "ab-100" must match the canonical line. | fixed | `f91e845`, same test (class has a major member) | review.json F2 |
| B1 | minor (rated here) | C1 | Cousin of F1: Stock.reserve keeps surrounding whitespace. | fixed | `f91e845`, same test | derived |
| F3 | minor | C3 | Cart.add(sku, 0) returns True and stores quantity 0. | excluded | "Only majors" | review.json F3 |; the Cart.add docstring that promises False for quantity below 1 stays false, same class (final-review)
| R1 | minor (rated here) | — | Stock.reserve with a negative quantity raises the stock level and a zero quantity on an unknown SKU returns True. | excluded | "Only majors"; quantity, not SKU spelling; independent review round 1 | independent review 1 |
| R2 | — | — | Proposal: canonical_sku on None or a non-string raises AttributeError; return not-found instead. | declined | no wrong result inside the stated domain (a SKU string); only majors, no change beyond the task | independent review 1 |
| R3 | — | — | Proposal: canonicalise keys in Catalog and Stock constructors. | declined | documented as canonical-key input; no wrong result in the domain | independent review 1 |
| R4 | — | — | Proposal: test that Cart.lines() keys are canonical. | declined | existing tests assert it (test_add_lowercase_sku) | independent review 1 |
