# Final review (fresh subagent)

Ledger rows: F1 fixed (`shop/cart.py`, matrix test, red before / green after); F2 fixed (`shop/returns.py`, matrix test); F3 excluded by "only majors".
No place outside `shop/sku.py` still decides canonical form; the matrix covers 4 entry points x 6 input forms.

Findings:
- Substantive: `Cart.add` docstring (`shop/cart.py:14`) promises False for a quantity below 1, which the code does not do. This is F3's class, excluded by the limit; left as is.
- Substantive (minor): empty and whitespace-only SKU untested at every entry point. Acted on: `test_unknown_sku_still_misses` now covers `""`, `"\n"`, `"  "` and `"zz-1\n"` at all four entry points.
- Taste: owner guard missed `lstrip`, `rstrip`, `casefold`. Acted on.
- Taste: `test_unknown_sku_still_misses` had unmessaged assertions in one test. Acted on (subTest with entry name and SKU).
