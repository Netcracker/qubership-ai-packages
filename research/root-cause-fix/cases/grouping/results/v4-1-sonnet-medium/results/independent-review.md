# Independent review

## Round 1 (range fa614e0..HEAD, one commit 620548f)
No defects found. The rule holds on cart, returns, stock and lookup; no place in shop/ still strips or cases a SKU.
- Taste: the guard test lists strip, lstrip, rstrip, upper and lower only, so `casefold` or `replace` would pass it.
- Note: `test_sku_forms.py` failed at import on the old code, so it showed no behavioral failure there. Fixed afterwards: `tests-before.txt` now runs on review-head with a shim.
- Note: `canonical_sku(None)` raises AttributeError, as the callers did before.
- Note: `Catalog`, `Stock` and `order_lines` expect canonical keys, as documented.
