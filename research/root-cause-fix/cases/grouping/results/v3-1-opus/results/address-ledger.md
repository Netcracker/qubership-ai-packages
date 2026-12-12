| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | K1 | Cart.add rejects a SKU the scanner sends, with its trailing newline. | fixed | `shop/cart.py` calls `canonical_sku` (`shop/catalog.py`); test `CartTest.test_add_accepts_any_case_and_surrounding_whitespace` |
| F2 | minor | K1 | match_return finds no order line for a SKU typed in lower case. | fixed | `shop/returns.py` calls `canonical_sku`; test `MatchReturnTest.test_match_accepts_any_case_and_surrounding_whitespace` |
| B1 | minor | K1 | Cousin of F1: Stock.reserve upper-cases the SKU but keeps the scanner's newline, so `reserve("AB-100\n", 1)` returns False. | fixed | `shop/stock.py` calls `canonical_sku`; test `StockTest.test_reserve_accepts_any_case_and_surrounding_whitespace` |
| F3 | minor | C3 | Cart.add accepts a quantity below 1. | excluded | "Only majors." |
| F4 | minor | C3 | Final review: the `Cart.add` docstring says a quantity below 1 returns False, and the code adds it. | excluded | "Only majors.": the same defect as F3, already at `review-head` (`shop/cart.py` docstring from c4d110a); it stands for a run that widens the limit |
| F5 | minor | K1 | Final review: an empty or whitespace-only SKU (`""`, `"\n"`) is not among the inputs each entry point must leave unmatched. | fixed | fc664b5: `""` and `"\n"` added to the four `*_blank_sku_or_one_that_differs_inside` tests |
