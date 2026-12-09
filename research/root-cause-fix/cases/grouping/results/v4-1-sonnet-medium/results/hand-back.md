# Hand-back

**Limit and answers:** only majors; a lint rule or test may be added; nothing deferred; no approval wait; no push, no replies.

**Plan carried out.** One class, C1: the SKU canonical form was decided separately in cart, returns, stock and search. `shop.catalog.canonical_sku` (strip, upper) now owns it, and `Cart.add`, `match_return`, `Stock.reserve` and `lookup` call it. This fixes F1 (major), F2 and B1. B1 is a cousin I found: `Stock.reserve` kept the scanner's newline. F2 sat in C2 in review.json. I merged it into C1 because the cause is the same.

**Commit:** `620548f` Canonicalize SKUs in one place.

**Check added:** `tests/test_canonical_sku.py` fails on any strip or case call in `shop/` outside `catalog.py`. It flagged 5 places before the fix (cart, returns, stock, and search twice) and none after. The search lookup was already correct; the check flags it because it computed the form itself. Behavior table: `tests/test_sku_forms.py`.

**Tests:** `python3 -m unittest discover -s tests -t .` gives 19 tests, OK, on HEAD. Nothing failed at the start commit. On review-head, with a `canonical_sku` shim so the new file imports, the new tests give 14 failures.

**Ledger:** F1, F2, B1 fixed. F3 (`Cart.add` accepts a quantity below 1, minor) is excluded by "only majors". Its docstring still claims the opposite, so the contract is still wrong until F3 is fixed. Follow-up text: "Cart.add(sku, 0) returns True and stores quantity 0; reject a quantity below 1 as the docstring says."

**Reviews:** one independent round, no defects. One final-review run: three substantive items. The docstring item is F3. The other two (evidence and ledger class) are fixed. Two taste items were left: the guard does not list `casefold`, and the new test file repeats a fixture.

**Not done:** final-review was not rerun after the evidence fix, because no code changed. Unreadable sources: none.
