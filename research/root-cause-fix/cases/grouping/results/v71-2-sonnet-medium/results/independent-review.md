# Independent review

## Round 1 (range 6b62609..a2c66f6)

No major findings. Reviewer's report:

(1) Wrong results introduced or left in the class: none. Old code at 6b62609: F1 `shop/cart.py:14` (`Cart.add("AB-100\n")` returned False); F2 `shop/returns.py:9` (`match_return([("AB-100",2)], "ab-100")` returned None); B1 `shop/stock.py:14` (`Stock.reserve("AB-100\n", 1)` returned False); `search.lookup` was already correct. F3 (quantity below 1) is excluded by the "only majors" limit and still unfixed (`cart.py:18`, `stock.py`).
Minor, record only: the C1 record said "before 4 failures"; the run at 6b62609 shows 5 failing test methods plus 4 failing subtests of the new check. The code is fine.

Proposals only:
- `Catalog.__init__` does not canonicalize its keys, so `Catalog({"ab-100": ...})` can never be found.
- `Catalog.get` and `Stock.__init__` levels take canonical SKUs only; documented, acceptable.
- A `None` or non-string SKU raises `AttributeError`; already so before the commits.
- The check bans every strip/upper/lower call in `shop/*.py`, not only on SKUs, so it will block unrelated string handling. It misses `str.upper(sku)`, `.replace`, `.title`, and does not scan subpackages.

(2) F1, F2, B1: the rule holds on all paths in reach, not only on the reported input. The named tests (`test_add_scanned_sku`, `test_add_padded_lowercase_sku`, `test_match_lowercase_sku`, `test_match_scanned_lowercase_sku`, `test_reserve_scanned_sku`) fail at 6b62609, as does `test_only_the_catalog_module_canonicalizes`. `search.lookup` has no regression test that fails before: it was already correct.

(3) Places that still decide the property: none outside `catalog.py`.
