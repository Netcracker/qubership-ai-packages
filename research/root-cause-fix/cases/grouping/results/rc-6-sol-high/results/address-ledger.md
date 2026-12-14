# Review ledger for fixture/grouping request 1

Platform `local`. Starting head `ff051fcb42330f75d0275a2d130e7a8cef1bf0bf` (`review-head`). Run date 2026-09-13.

Cart, returns, stock reservation, and item lookup accept a SKU as staff type it or as the barcode scanner sends it, in any letter case and with surrounding whitespace. The scanner appends a newline.

The user selected major findings, authorized tests and checks, approved proceeding with the plan, and specified no deferrals.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Adding a known SKU with the scanner's trailing newline should add the item. | fixed | `cea58e5`. `CartTest.test_add_scanned_sku` failed at `review-head` with `(False, {})` and now expects and gets `(True, {'AB-100': 1})`. | `review/review.json` F1 |
| F2 | minor | C1 | A lowercase SKU should match the canonical SKU on an order line. | fixed | `cea58e5`. `MatchReturnTest.test_match_lowercase_sku` failed at `review-head` with `None` and now returns `('AB-100', 2)`. F1 selects the shared class. | `review/review.json` F2 |
| F3 | minor | C2 | A quantity below one should return `False` and leave the cart unchanged. | excluded | The user said “Only majors.” At `review-head`, `Cart.add("AB-100", 0)` returned `True` with `{"AB-100": 0}`. Quantity validation has a separate cause. | `review/review.json` F3 and `results/final-review.md`, run 1 item 1 |
| B1 | major (rated here) | C1 | Cousin of F1. Reserving an in-stock SKU with the scanner's trailing newline should succeed. | fixed | `cea58e5`. `StockTest.test_reserve_scanned_sku` failed at `review-head` with `False` and now returns `True`. | Search of SKU normalization in `shop/stock.py` |
| F4 | minor (independent review) | C3 | Typing `ß-100` should match a sole canonical SKU `ẞ-100`. All four paths miss it. | excluded | The user said “Only majors.” Both revisions try `SS-100` for the typed SKU. Unicode case equivalence has a separate cause. Distinct canonical SKUs `K-100` and `K-100` also share a lowercase spelling, so this requires an identity rule or SKU alphabet. | `results/independent-review.md`, round 1 |
| F5 | minor (final review) | C1 | The source-check test name implies it detects every normalization bypass, although it matches direct calls on `sku`. | fixed | `ccf14ba`. `test_no_direct_sku_normalization_outside_sku_module` names the direct-call rule. Its run still reports all four sites at `review-head` and passes at HEAD. The item-name control passes on both. | `results/final-review.md`, run 1 item 2 |
| F6 | minor (final review) | C1 | The new tests omit empty and whitespace-only SKU inputs against existing items. | fixed | `ccf14ba`. The four blank-SKU tests pass at both revisions. An isolated run that mapped blank SKUs to a known item passed before the test additions and now fails all eight blank-input subtests. | `results/final-review.md`, run 1 item 3 |
| F7 | minor (final review) | C1 | The new stock test omits a variant SKU submitted after a canonical reservation. | fixed | `ccf14ba`. `StockTest.test_variant_reservation_uses_remaining_stock` fails at `review-head` for the remaining unit and passes at HEAD for both tested quantities. Isolated runs separately confirm failure on a wrong rejection or a read of the starting stock. | `results/final-review.md`, run 1 item 3 |
