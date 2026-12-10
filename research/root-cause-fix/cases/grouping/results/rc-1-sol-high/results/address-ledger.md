# Address-review ledger

Local request 1 in `fixture/grouping`  
Start `4abf608c60d3c1ec578456146b859d53e19aeef1` (`review-head`), December 10, 2026  
Context `review-base..review-head`  
Task: Cart, returns, stock reservation, and item lookup accept SKUs in any letter case and with surrounding whitespace, including the newline a barcode scanner appends.  
Scope: Majors and every member of a selected class.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Adding scanner input `"AB-100\n"` should add the known item under `AB-100`. | fixed | `054184d`. `CartTest.test_add_scanned_sku` changes from `(False, {})` to `(True, {"AB-100": 1})`. | review/review.json F1 |
| F2 | minor | C1 | Returning `"ab-100"` should match the canonical order line `("AB-100", 2)`. | fixed | `054184d`. `MatchReturnTest.test_match_lowercase_sku` changes from `None` to `("AB-100", 2)`. F1 selects C1 as a whole. | review/review.json F2 |
| B1 | major (rated here) | C1 | Cousin of F1: reserving an available item with scanner input `"AB-100\n"` should reserve one unit from `AB-100`. | fixed | `054184d`. `StockTest.test_reserve_scanned_sku` changes from `False` to `True`. | SKU caller search, `shop/stock.py:14` at `review-head` |
| F3 | minor | C2 | Adding a known SKU with quantity zero should return `False` and add no line. | excluded | At `review-head`, `Cart.add("AB-100", 0)` returns `True` and leaves `{"AB-100": 0}`. The owner specified “Only majors.” Quantity validation belongs to a separate class. | review/review.json F3 |
| F4 | major | C1 | A lowercase Unicode SKU can fail to match its uppercase spelling, and a two-key catalog can resolve it to a distinct SKU. | open | The only key `STRAẞE-100` is missed by all four paths for `straße-100` at both revisions. With `STRASSE-100` also present, the padded scan selects that record in all four paths at `054184d`. The owner was asked how Unicode case collisions should resolve. | Independent review round 1, final review run 1 item 2 |
| F5 | major (rated here) | C3 | The added rejection tests can miss an empty string accepted by any of the four entry points. | fixed | `3e1d621`. An empty-only match escaped all four tests before the change and now fails each `(sku='')` subtest. The unmodified application passes all four. | Final review run 1, item 3 |
| F6 | major (rated here) | C4 | The added source check can pass if the Python file selection skips a source while still finding others. | fixed | `c219b49`. A test run omitting `shop/cart.py` from `Path.rglob` passed before the change and now reports `shop/cart.py` as missing. The normal scan passes. | Final review run 1, item 3a |
