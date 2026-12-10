# Independent review

## Round 1 (range 3b0c399..ab20313)

Verdict: no wrong results introduced or left in class C1, and no place outside `shop/catalog.py` still decides SKU form. All 15 tests pass at HEAD.

Wrong results: none.

Proposals (not defects of this run):
- `canonical_sku` raises `AttributeError` on `None` or a non-string; `sku.upper()` and `sku.strip()` did the same at 3b0c399.
- `Catalog.get` takes only a canonical SKU; `Catalog.get("ab-100")` returns None. Every caller canonicalizes first.
- `match_return` and `Stock` levels assume stored SKUs are canonical; nothing enforces it.
- The AST guard only catches `upper`, `lower`, `strip`, `lstrip`, `rstrip` and `casefold`; `str.upper(sku)`, `re` or `translate` would pass.

Per row: the new test file run against 3b0c399 fails 15 subtests. Cart.add (F1) fails on 5 whitespace spellings; match_return (F2) fails on `"ab-100"`, `"Ab-100"`, `"\tab-100\t"`, `"ab-100\r\n"`; Stock.reserve (B1) fails on the same 5 as Cart.add; lookup passed already (refactor only). The unknown-SKU control passes before and after. The AST guard fails at 3b0c399 and passes at HEAD. The rule holds on all paths in reach.

Places still deciding SKU form outside the owner: none.
