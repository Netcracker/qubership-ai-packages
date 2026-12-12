| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart.add rejects a SKU the scanner sends, with its trailing newline. | fixed | `shop/cart.py` calls `canonical_sku` (`shop/catalog.py`); test `CartTest.test_add_sku_as_typed_or_scanned` |
| F2 | minor | C1 | match_return finds no order line for a SKU typed in lower case. | fixed | `shop/returns.py` calls `canonical_sku`; test `MatchReturnTest.test_match_sku_as_typed_or_scanned` |
| B1 | major | C1 | Cousin of F1: Stock.reserve reserves nothing for a SKU the scanner sends, with its trailing newline. | fixed | `shop/stock.py` calls `canonical_sku`; test `StockTest.test_reserve_sku_as_typed_or_scanned` |
| F3 | minor | — | Cart.add accepts a quantity below 1. | excluded | "Only majors." |
| R1 | minor | C1 | Independent review round 1: item lookup has no test over the typed and scanned input forms. | fixed | test `LookupTest.test_lookup_sku_as_typed_or_scanned` |
| R2 | minor | C1 | Independent review round 1: the guard's module docstring claims every SKU goes through `canonical_sku`, but the check sees only calls on a name containing "sku". | fixed | `tests/test_sku_canonical_form.py` module docstring names the forms the check sees and the forms it misses |
| S1 | substantive | C1 | Final review run 1: no entry-point table has a tab, though C1 names surrounding spaces and tab. | fixed | `"\tAB-100"` added to the table in `test_cart.py`, `test_returns.py`, `test_stock.py`, `test_search.py` |
| S2 | substantive | — | Final review run 1: the "or None" result of `lookup` has no test. | fixed | test `LookupTest.test_lookup_unknown_sku` |
| S3 | substantive | C1 | Final review run 1: an empty or whitespace-only SKU, and stock's unknown-SKU path, are untested. | fixed | tests `CanonicalSkuTest.test_a_sku_of_only_whitespace_becomes_empty`, `CartTest.test_add_sku_of_only_whitespace_is_unknown`, `StockTest.test_reserve_unknown_sku` |
