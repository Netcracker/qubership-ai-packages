# Independent review, round 1 (range f9d42e8..2f51db7)

Wrong results introduced or left in the class: none.

Proposals (not defects in the class):
- `canonical_sku(None)` or any non-str raises `AttributeError` (`shop/sku.py:9`); outside the stated rule.
- Nothing enforces canonical keys in `Catalog`, `Stock` or `order_lines` (e.g. `Stock({"ab-100": 1})` can never be reserved); by contract per the docstrings.
- The test checks truthiness only; it does not check that `Cart.lines()` merges spellings into one key or that `reserve` decrements the same entry.

Rows: F1 (`shop/cart.py:16`), F2 (`shop/returns.py:11`), B1 (`shop/stock.py:16`) hold on all paths in reach; `tests/test_sku_forms.py` fails without the fix (11 failures on f9d42e8: cart, returns, stock). `lookup` already behaved right at f9d42e8; its change only moves code.
Owner: no place in `shop/` other than `shop/sku.py:9` calls upper/lower/strip/casefold.
