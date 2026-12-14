# Hand-back

Limit: only majors. No questions were needed; no push, no replies.

**Fixed (a6c5271, fef92f1).** SKU canonicalization was decided separately in four entry points (cart upper-cased only, returns stripped only, stock upper-cased only). `shop.catalog.canonical_sku` (strip + upper) now owns it and `Cart.add`, `match_return`, `lookup` and `Stock.reserve` call it. F1 (major) fixed; F2 (minor) is the same decision and fixed with the class; B1, `Stock.reserve("AB-100\n")`, was a cousin and is fixed too.

**Check.** `tests/test_sku_canonical.py` fails on any strip/upper/lower/casefold/replace call in `shop/` outside `canonical_sku`. On `review-head` it flags 5 places (`results/check-before.txt`); it passes now. `tests/test_sku_forms.py` runs four entry points over five valid and three invalid forms: 10 failures on `review-head` (`results/tests-before.txt`).

**Tests.** `python3 -m unittest discover -s tests -t .`: 15 tests OK at HEAD (`results/tests-after.txt`); the 12 earlier tests passed at the start.

**Not fixed.** F3 (`Cart.add(sku, 0)` returns True and stores 0) is excluded by your limit. Its docstring in `shop/cart.py` still promises False, which is ledger row B2, also excluded. Fix both when you want it.

**Reviews.** One independent-review round: no wrong results, only proposals (canonicalizing keys in `Catalog`/`Stock`, non-string SKUs raising `AttributeError`). I took the widening of the check, so no second round. final-review ran once, on `a6c5271`, and I committed `fef92f1` after it; it found two substantive items, both listed above, and some taste points (stored-key assertion, overlap with old tests, no red run for the widening), which I left.

**For you to do.** The message of `a6c5271` says "Stock.reserve did neither strip", which is wrong: the base upper-cased there. I did not rewrite history. All sources were readable.
