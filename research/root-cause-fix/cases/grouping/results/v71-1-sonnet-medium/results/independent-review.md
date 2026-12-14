# Independent review, round 1 (range 4b6e09e..a6c5271)

No wrong results remained in the class at the head. Fixed at a6c5271: F1 (cart.py:16), F2 (returns.py:11), B1 (stock.py:16); lookup was already right.
Rule holds on all four entry points. tests/test_sku_forms.py fails at 4b6e09e for _cart, _return, _reserve and passes for _lookup; tests/test_sku_canonical.py flags exactly 5 stray calls at 4b6e09e.

Proposals (not defects):
- Catalog, Stock and match_return's order_lines do not canonicalize their keys; nothing enforces the docstring.
- A non-string SKU raises AttributeError in all four entry points (same at 4b6e09e).
- The check misses casefold, replace, re.sub, translate, hand-written normalizers, and subpackages. (Taken in fef92f1: casefold, replace and rglob added; no new round, as the check is a test this run added.)
- Old per-module tests overlap with test_sku_forms.py.
- Catalog.get compares exactly by design.
