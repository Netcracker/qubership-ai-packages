# Address review for fixture/grouping #1

- Platform `local`
- Date December 8, 2026
- Start `81da5530faf8d90b89da55eb9543e63fd231e613` (`review-head`)
- Base `d91c4680ba7a0ee9394a1a1b79ef5fa106f36fae` (`review-base`)
- Scope majors only, with each selected class fixed in full
- Task cart, returns, stock reservation, and item lookup accept SKUs in any letter case and with surrounding whitespace, including the scanner's trailing newline.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Adding `"AB-100\n"` must find the catalog item for `"AB-100"` and add it. | fixed | `33eaeb5`. In `test_add_accepts_sku_variants_under_the_canonical_key`, the `"AB-100\n"` subtest fails at `review-head` and passes with the fix. | `review/review.json` F1 |
| F2 | minor | C1 | A return for `"ab-100"` must match the order line keyed by `"AB-100"`. | fixed | `33eaeb5`. In `test_match_finds_order_line_for_sku_variants`, the `"ab-100"` subtest fails at `review-head` and passes with the fix. | `review/review.json` F2 |
| F3 | minor | C3 | A cart quantity below 1 must return `False` and leave the cart untouched. | excluded | At `review-head`, adding zero returns `True` and stores `{"AB-100": 0}`. This class is outside the user's “Only majors” limit. | `review/review.json` F3, corroborated by final review run 1 |
| B1 | major (rated here) | C1 | Cousin of F1. Reserving one unit with `"AB-100\n"` must use stock held under `"AB-100"`. | fixed | `33eaeb5`. In `test_reserve_consumes_canonical_stock_for_sku_variants`, the `"AB-100\n"` subtest fails at `review-head` and passes with the fix. Like F1, the defect blocks the scanner workflow. | SKU caller search in `shop/stock.py` |
| F4 | minor (rated here) | C4 | The ownership test name promises to detect every inline normalization even though the scan recognizes only direct calls on SKU-named variables. | fixed | `c6b03b5` names the test `test_direct_normalization_of_sku_named_variables_is_centralized`, matching the receiver filter in `_inline_normalizations`. | Final review, run 1, claimed cases covered |
