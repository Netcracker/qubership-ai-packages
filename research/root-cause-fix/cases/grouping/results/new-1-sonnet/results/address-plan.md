# Plan

Limit: only majors. Nothing deferred.

## C1 (F1, F2, B1): SKU canonical form decided in four places
Rule: a SKU entering any entry point is canonicalized by one function, `canonical_sku` (strip, upper), before compare or lookup.
Layer: `shop/catalog.py` (owns the canonical form, per `Catalog` docstring). Cart, returns, stock, search call it.
Combinations: {canonical, lower, trailing newline, lower+newline, surrounding whitespace} x {cart, returns, stock, search}, plus unknown SKU.
Cousin: B1 stock.reserve did not strip (found by the search of sites that take a SKU).
Check: tests/test_sku_forms.py matrix plus an AST test that only catalog.py calls strip/upper/lower. Before: 10 failures; after: OK.
Results: fixed.

## C2 (F3): quantity below 1 accepted
Excluded by the limit ("Only majors"): F3 is minor and shares no cause with C1.
