| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart.add rejects a SKU the scanner sends, with its trailing newline. | fixed | `shop/cart.py` uses `canonical_sku`; test `test_cart_add` |
| F2 | minor | C1 (merged from C2) | match_return finds no order line for a SKU typed in lower case. | fixed | same cause as F1; `shop/returns.py`, test `test_match_return` |
| F3 | minor | C3 | Cart.add accepts a quantity below 1. | excluded | "Only majors" |
| B1 | major | C1 | Cousin of F1: Stock.reserve keeps whitespace, so a scanned SKU reserves nothing. | fixed | `shop/stock.py`, test `test_stock_reserve` |
| B2 | — | C1 | Cousin of F1: search.lookup computed the canonical form itself. | fixed | moved to `canonical_sku`, test `test_lookup` |
