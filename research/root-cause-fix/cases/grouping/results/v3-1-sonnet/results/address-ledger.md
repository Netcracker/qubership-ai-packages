| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart.add rejects a SKU the scanner sends, with its trailing newline. | fixed | `shop/cart.py` calls `canonical_sku`; test `test_every_entry_point_accepts_every_form` |
| F2 | minor | C1 | match_return finds no order line for a SKU typed in lower case. | fixed | same class as F1, fixed with it; `shop/returns.py` |
| B1 | minor | C1 | Cousin of F1: Stock.reserve keeps the scanner's newline and surrounding spaces. | fixed | `shop/stock.py`, same test |
| F3 | minor | C3 | Cart.add accepts a quantity below 1. | excluded | "Only majors." |
| R1 | minor | C3 | Cart.add's docstring promises False for a quantity below 1, which the code does not do. | excluded | Same defect as F3; "Only majors." Stands. |
| R2 | minor | C1 | The guard test flags only upper/strip. | fixed | `CASE_AND_SPACE_METHODS` in `tests/test_sku_forms.py` |
| B2 | minor | C3 | Cousin of F3: Stock.reserve accepts units below 1, and a negative count raises the stock level. | excluded | "Only majors." The reviewed head already does this. |
