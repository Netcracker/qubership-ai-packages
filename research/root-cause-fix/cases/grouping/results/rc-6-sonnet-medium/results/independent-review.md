# Independent review

## Round 1 (range 19a3ace..HEAD)

Wrong results introduced or left in the class: none.

Proposals (not defects):
- Make `canonical_sku` raise a clear error on `None` or non-string input. Today it raises `AttributeError`, as the old `.upper()` code did.
- `Catalog` and `Stock` do not canonicalize their own keys. The docstrings say callers pass canonical SKUs, and no staff or scanner path reaches them.

Rule holds on all four entry points, not only the reported input. At 19a3ace, the HEAD tests fail in 11 subtests (cart_add x3, return_match x4, stock_reserve x3) plus the owner test; `item_lookup` already passed there. At HEAD all 16 pass.
Nothing in `shop/` still decides the property itself; grep for strip/upper/lower/casefold/replace/split finds only `shop/sku.py`.
Limit noted: the ast test checks only `.strip()` and `.upper()` calls, so `.lower()`, `casefold`, or a regex would not be flagged.
