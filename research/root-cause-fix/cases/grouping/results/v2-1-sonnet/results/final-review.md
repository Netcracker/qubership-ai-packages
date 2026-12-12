# Final review

Run 1 (fresh subagent; no code changed afterwards, so no rerun).

Ledger: F1 fixed (`shop/cart.py:16`, matrix site=cart); F2 fixed (`shop/returns.py:11`); F3 excluded by "Only majors."; B1 fixed (`shop/stock.py:15`). Class C1: nothing outside `shop/sku.py` still strips or upper-cases; all 16 site x input combinations are tested.

Substantive:
- `shop/cart.py:13`: `Cart.add` docstring says False for a quantity below 1, code never checks. Asked to delete that clause. Not acted on: it is F3's defect (the docstring is its spec), already at review-head, and excluded by the limit. Recorded as B2.

Taste (not acted on):
- `tests/test_sku.py:62`: no empty or whitespace-only SKU in the unknown-SKU control.
- `shop/catalog.py:12`: non-canonical keys given to Catalog, Stock, order_lines are untested (documented contract).
- `tests/test_sku.py:60`: the guard sees only `.strip()` and `.upper()`; a new SKU site that skips `canonical` is not caught.
- `tests/test_sku.py:25`: compound boolean helpers give weak failure reports; the unknown-SKU test has no subTest.
- No red-run or mutation evidence was stated (the red run is in `check-before.txt`).
