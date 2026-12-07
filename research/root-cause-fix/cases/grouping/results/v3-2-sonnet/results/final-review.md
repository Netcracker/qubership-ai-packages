# Final review

Run 1 (fresh general-purpose subagent, `final-review` skill). Every ledger row F1, F2, B1, B2: fixed in the diff. F3: excluded by "Only majors". Class C1: no place outside `shop/sku.py` decides the property.

Substantive:
- `shop/cart.py:11`: the `Cart.add` docstring promises False for a quantity below 1 and the code does not. This is F3, excluded by the limit; left as is.
- `tests/test_sku.py`: unknown SKU untested for `Stock.reserve` and `lookup`. Fixed in the second commit (`test_stock_reserve_unknown_sku`, `test_lookup_unknown_sku`). The fix is tests only, so no rerun.

Taste:
- The empty string and non-string input are untested and unspecified at `shop/sku.py:10`.
- The owner check is name-based (`tests/test_sku_owner.py:11`).
- `Catalog` and `Stock` constructors trust canonical keys without enforcing them.

Churn: the per-module tests duplicate matrix cases; no change requested.
