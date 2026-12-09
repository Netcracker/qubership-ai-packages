# Final review

## Run 1 (fa614e0..620548f)
Substantive:
1. `shop/cart.py:11-14`: the `Cart.add` docstring says a quantity below 1 returns False; the code returns True. This is F3, excluded by "only majors". Left as is.
2. `results/tests-before.txt`: the red run failed at import, so it did not show the behavior tests fail on the old behavior. Fixed: rerun on review-head with a `canonical_sku` shim, 14 failures including each of F1, F2 and B1.
3. Ledger put F2 in C1, review.json in C2, with no note. Fixed: the ledger's class cell now says it was merged.
Taste: the guard omits `casefold`; `test_sku_forms.py` repeats the fixture of the per-module test files. Both left.
Rows: F1, F2, B1 supported (after item 2); F3 excluded supported.
