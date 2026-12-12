# Final review

## Run 1 (07ab81c..44a776c)

Ledger rows: F1, F2, B1 fixed, evidence supports each (the entry point x form test, 16 red cases in `check-before.txt`). F3 excluded: holds (minor, limit "only majors", C3 has no major member).

Substantive (1):
- `shop/cart.py:14-16`: the `Cart.add` docstring says it "Returns False, and adds nothing, for an unknown SKU or a quantity below 1", but the code never checks the quantity. The reviewer's options: drop the clause, or fix F3.

Items 2 to 7: none. Claimed cases are covered by `test_every_entry_point_accepts_every_form` and `test_only_catalog_normalizes_skus`; the negative control is `test_unknown_sku_still_rejected`; names and failure messages are fine; no sibling normalizes a SKU outside `catalog.py`.
Minor, not findings: an empty or whitespace-only SKU and a `None` SKU are untested and not claimed.
Taste: none. Churn: none.
