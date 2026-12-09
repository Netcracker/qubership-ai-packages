# Independent review

## Round 1 (07ab81c..44a776c)

1. Findings on the commits: none. The diff is the `catalog.canonical_sku` helper, four call-site swaps and the new test file. No behaviour change or regression found. `Cart.add` accepting a quantity below 1 (F3) is left alone as instructed (`shop/cart.py:19`). Tests: 16 OK.
   Weakness in the check, not a defect: `sku_normalizations` (`tests/test_sku_forms.py:41-49`) flags only method calls on a bare name `sku` or `code`. It would miss `casefold()`, `replace()`, `str.upper(sku)`, an alias, or a SKU in another variable such as `line_sku`. No file in `shop/` has any of these today.
2. Fixed rows: F1, F2 and B1 hold on every path in reach. With the 07ab81c `shop/` the table fails on exactly 16 cases (12 table cases, 4 `SkuOwnerTest` subtests). `search.lookup` already normalized correctly; only the AST check fails for it without the fix. Negative control and `name.strip()` control present.
3. Places in `shop/` that still decide the property: none. `grep` finds `upper`/`lower`/`strip` only in `catalog.py:6` and two docstrings. `Catalog.get` takes a canonical SKU by contract and every caller canonicalizes first.
