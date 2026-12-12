| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart.add rejects a SKU the scanner sends, with its trailing newline | fixed | `shop/cart.py` uses `sku.canonical`; `tests/test_sku.py` site=cart |
| F2 | minor | C1 | match_return finds no order line for a SKU typed in lower case | fixed | same cause as F1; `shop/returns.py`, test site=returns |
| F3 | minor | C3 | Cart.add accepts a quantity below 1 | excluded | "Only majors." |
| B1 | major | C1 | Cousin of F1: Stock.reserve upper-cases but does not strip the scanned SKU | fixed | `shop/stock.py`, test site=stock |
| B2 | minor | C3 | Final-review: Cart.add docstring promises False for quantity below 1 | excluded | same defect as F3 (docstring is its spec), already at review-head; "Only majors." |
