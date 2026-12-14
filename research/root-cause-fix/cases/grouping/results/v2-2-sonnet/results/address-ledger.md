| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart.add rejects a SKU the scanner sends, with its trailing newline | fixed | `shop/cart.py` calls `catalog.canonical_sku`; test `test_every_entry_point_accepts_every_form` |
| F2 | minor | C1 | match_return finds no order line for a SKU typed in lower case | fixed | same class as F1 (one canonical-form owner); `shop/returns.py`, same test |
| B1 | major | C1 | Cousin of F1: Stock.reserve rejects a scanned SKU with a newline. | fixed | `shop/stock.py`, same test |
| F3 | minor | C3 | Cart.add accepts a quantity below 1 | excluded | "Only majors" |
