# Hand-back

**Limit:** "Only majors". No intent questions were open.

**Plan carried out.** F1 (major) and F2 (minor) have one cause: five modules each stripped or upper-cased a SKU on their own, and none did both. I merged C2 into C1 and fixed it whole. `shop/sku.py: canonical_sku` now owns the canonical form. `Cart.add`, `match_return`, `Stock.reserve` and `lookup` all call it.

**Cousins.** B1: `Stock.reserve` did not strip, so a scanned SKU reserved nothing. Fixed. B2: `lookup` computed the form itself and now calls the owner.

**Check.** `tests/test_sku_owner.py` fails on any strip or case-fold of a SKU-named value outside `shop/sku.py`. On `review-head` it flags `cart.py:14`, `returns.py:9`, `search.py:6` and `stock.py:14` (`results/check-before.txt`); it passes on the fix (`results/check-after.txt`). It is name-based, so `raw.strip()` on another name is not seen.

**Ledger.** F1, F2, B1, B2 fixed. F3 (quantity below 1, C3) excluded by "Only majors". The reviewers also noted that the `Cart.add` docstring still promises that and that `Stock.reserve` accepts negative units. Both belong to that excluded class and stand, so a wider limit in another run would cover them.

**Reviews.** One independent-review round (fresh subagent; its fixes changed no behavior). Final-review run once. Its one fixable substantive finding was missing unknown-SKU tests for reserve and lookup, now added. 25 tests pass.

Workers: none. Nothing pushed, no replies sent. Two commits on `main`.
