# Review ledger

Local request `fixture/grouping#1`, December 9, 2026. Start `c92b3172967a19d4155e699a82270be55298a114` (`review-head`). Base `8161e9bbe0b1e74fb97c97794d9d3f48b406011a` (`review-base`).

The task covers cart, returns, stock reservation, and item lookup. Each accepts staff and scanner SKUs in any letter case and with surrounding whitespace, including the scanner's trailing newline.

The owner selected majors, allowed a lint rule, a test, or a change to the test command, and asked to proceed without approval. No findings are deferred. The request is local and has no review threads.

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Adding `"AB-100\n"` to a cart with `AB-100` in the catalog should succeed. | fixed | `5a82f03`. `CartTest.test_add_typed_or_scanned_sku_uses_canonical_line` fails for `"AB-100\n"` at `review-head` and passes at the fix. | `review/review.json` F1 |
| F2 | minor | C1 | Returning `"ab-100"` against an order with `("AB-100", 2)` should return that line. | fixed | `5a82f03`. `MatchReturnTest.test_typed_or_scanned_sku_matches_order_line` fails for `"ab-100"` at `review-head` and passes at the fix. | `review/review.json` F2 |
| F3 | minor | C3 | Adding zero units of a known SKU should return `False` and leave the cart empty. | fixed | `4f76f61`. `CartTest.test_add_quantity_below_one_leaves_cart_empty` fails for `("AB-100", 0)` at `review-head` and passes at the fix. B2 brought the same quantity rule into scope. | `review/review.json` F3 |
| B1 | major (rated here) | C1 | Cousin of F1. Reserving one unit with `"AB-100\n"` should succeed when `AB-100` has a unit in stock. | fixed | `5a82f03`. `StockTest.test_reserve_typed_or_scanned_sku_reduces_canonical_stock` fails for `"AB-100\n"` at `review-head` and passes at the fix. | Search for SKU transformations in `shop/stock.py` |
| B2 | minor (rated here) | C3 | With a scanned SKU for a known item, adding fewer than one unit should return `False` and leave the cart empty. | fixed | `4f76f61`. `CartTest.test_add_quantity_below_one_leaves_cart_empty` passes for `("AB-100\n", 0)` at `review-head`, fails at `5a82f03`, and passes at the fix. | Independent review round 1 |
| B3 | minor (rated here) | C4 | A typed `"ß-100"` should match a sole stored key `"ẞ-100"` under the task's case rule. | excluded | All four entry points reject this spelling at `review-head`, `5a82f03`, and `4f76f61`. The uppercase spelling matches. Python uppercases `ß` to `SS`. Owner's limit: “Only majors.” | Independent review round 2, final-review run 1 ledger verification |
| B4 | minor (rated here) | C5 | The architecture test's name implies coverage of SKU conversion through aliases. Its assertion inspects direct case and whitespace method calls on the name `sku`. | fixed | `b0cc2e1`. Both test names and the failure message refer to calls on `sku`. The check still reports the four direct calls at `review-head` and passes at the fix. | Final-review run 1 |
