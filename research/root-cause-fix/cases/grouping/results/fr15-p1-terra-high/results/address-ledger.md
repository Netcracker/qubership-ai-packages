# Address ledger

Start: d54bdebe1d889552529c918c4f574eda8e6cc34e
Date: 2026-12-11
Request: local fixture/grouping 1

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart must accept a scanner SKU ending in a newline. | fixed | 1a5071a; test_sku_variants_across_entry_points, cart scanner subtest failed before and passes after. | review.json F1 |
| F2 | minor | C1 | Returns must match a lowercase SKU to its canonical order line. | fixed | 1a5071a; test_sku_variants_across_entry_points, returns lowercase subtest failed before and passes after. | review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F1: stock reservation must accept a scanner SKU ending in a newline. | fixed | 1a5071a; test_sku_variants_across_entry_points, stock scanner subtest failed before and passes after. | SKU search |
| F3 | minor | C2 | Cart must reject a quantity below one without adding a line. | excluded | User limited this run to majors; Cart.add accepts zero. | review.json F3; final review 1 |
| F4 | minor (rated by reviewer) | C1 | A lowercase Unicode SKU must match its uppercase canonical key, including `i\u0307-1` and `İ-1`. | open | Independent review round 1; case-insensitive collisions between canonical keys require an intent decision. | independent review 1 |
| F5 | major (rated here) | C1 | The tests must cover empty and whitespace-only input with and without an empty canonical key. | fixed | 51dfab1; the whitespace-only known-key cart and stock subtests fail at start and pass at HEAD; all empty-key controls pass at HEAD. | final review 1 |
