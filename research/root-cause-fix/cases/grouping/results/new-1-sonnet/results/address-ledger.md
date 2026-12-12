| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart.add rejects a SKU the scanner sends, with its trailing newline | fixed | `shop/cart.py` uses `canonical_sku`; tests `test_cart_add` |
| F2 | minor | C1 | match_return finds no order line for a SKU typed in lower case | fixed | same class as F1; `shop/returns.py`, test `test_match_return` |
| F3 | minor | C3 | Cart.add accepts a quantity below 1 | excluded | "Only majors" |
| B1 | minor | C1 | Cousin of F1: Stock.reserve did not strip whitespace from the SKU. | fixed | `shop/stock.py`, test `test_stock_reserve` |
| B2 | minor | C3 | Cousin of F3: Stock.reserve accepts units below 1 (a negative value raises stock). Found by the independent review; present at review-head. | excluded | "Only majors"; class C3 |
