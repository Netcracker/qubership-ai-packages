# Final review

Run 1 (fresh subagent, over `git diff review-base HEAD`, with the ledger and the C1 rule, layer and combinations).

Ledger: F1, F2, B1, R2 fixed (named hunks and tests). F3 and R1 excluded by "only majors". No row lacked one of the four statuses.

C1: no place outside `canonical_sku` decides the form. `SkuFormsTest` covers 4 entry points x 7 forms, plus the negative controls ("AB 100", "ZZ-1") on all four.

Substantive: none. Excluded: `shop/cart.py:13`, the `Cart.add` docstring promises False for a quantity below 1 (R1).

Taste:
1. `tests/test_sku_forms.py:70-76`: the guard misses `str.upper(sku)`, `translate`, `replace`, `re.sub` and a compare that skips `canonical_sku`. The behavior matrix is the stronger check. A guard that asserts each entry point imports `canonical_sku` would be tighter.
2. `shop/stock.py:15`: the `Stock.reserve` docstring omits that an unknown SKU also returns False.
3. `shop/stock.py:18`: `Stock.reserve` accepts `units < 1`, same class as F3, excluded by the limit. A negative reservation raising stock may qualify as major. Say so in the hand-off.
4. `shop/search.py:7`: the `lookup` docstring's first sentence is long. It reads fine.

Churn (not reported): the per-module tests partly duplicate `SkuFormsTest`.
