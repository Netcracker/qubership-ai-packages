# Independent review

## Round 1 (range 65bb1fa..29c4651)

(1) Wrong results introduced or left in the class: none. Proposals, none a wrong result:
- `tests/test_sku_owner.py:6-7`: the ast check sees only method calls such as `x.strip()`; it misses `map(str.upper, ...)`, `str.strip(x)`, `x.translate(...)`, and `x.title()`. It fits the stated rule.
- `Catalog.__init__` and `Stock.__init__` do not canonicalize their keys; documented as caller responsibility.
- `tests/test_search.py` and `tests/test_stock.py` had one blank line before `if __name__`; PEP 8 wants two.

(2) Fixed rows: F1, F2, B1 each hold on every path in their reach; each named test fails without the fix (10 tests failed with the four old modules swapped back in). `test_lookup_lowercase_scanned_sku_with_spaces` and the three inner-space tests pass without the fix; they are boundary pins.

(3) Other places in `shop/` that decide the canonical form: none. A grep for strip, upper, lower, casefold, title, replace, translate, normalize, slicing, and `re.` finds only `shop/sku.py:9`.

Disposition: the blank-line proposal was taken (wording-only, second commit). The other two proposals were not taken: the check's reach matches the rule, and key canonicalization at construction is outside the task statement. No second round: no fix changed behavior.
