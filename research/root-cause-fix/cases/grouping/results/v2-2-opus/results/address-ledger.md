| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | K1 | Cart.add rejects a SKU the scanner sends, with its trailing newline. | fixed | `shop/cart.py` calls `canonical_sku` (`shop/catalog.py`); tests `test_add_scanned_sku`, `test_typed_or_scanned_sku_acts_as_canonical` |
| F2 | minor | K1 | match_return finds no order line for a SKU typed in lower case. | fixed | `shop/returns.py` calls `canonical_sku`; tests `test_match_lowercase_sku`, `test_typed_or_scanned_sku_acts_as_canonical` |
| B1 | minor | K1 | Cousin of F1: Stock.reserve upper-cases the SKU but keeps the scanner's newline, so a scanned SKU reserves nothing. | fixed | `shop/stock.py` calls `canonical_sku`; tests `test_reserve_scanned_sku`, `test_typed_or_scanned_sku_acts_as_canonical` |
| F3 | minor | C3 | Cart.add accepts a quantity below 1. | excluded | "Only majors." |
