SKU handling is now fixed in one place: `canonical_sku` in `shop/catalog.py`, which strips and upper-cases. Cart, returns, stock reservation and item lookup all call it. The full suite passes (19 tests). Nothing was pushed and nobody was replied to.

**Limit:** only majors, nothing deferred. The only major, F1, shares a root cause with F2 (minor), so F2 was fixed with it. B1 is a cousin I found: `Stock.reserve` never stripped whitespace, and it is fixed too.

**Excluded:** F3 (`Cart.add` accepts a quantity below 1) is a minor in a separate class. B2 is the same defect in `Stock.reserve`, where a negative `units` raises stock. Both are unfixed. The `Cart.add` docstring still claims it returns False for a quantity below 1, which is false, and final-review flagged it. Widen the limit in another run to fix these.

**Check:** `tests/test_sku_forms.py` runs every entry point over five forms of one SKU, plus unknown and blank SKUs. It also requires every public function with a `sku` parameter outside `catalog.py` to call `canonical_sku`. On `review-head` it gives 10 failures; on the fixed code it passes.

**Reviews:** one independent-review round by a fresh subagent (no cross-review skill is installed) found nothing new. final-review's substantive findings are fixed except the F3 docstring above. I did not rerun it afterwards, since only tests and the commit message changed.

Results are in `results/`.
