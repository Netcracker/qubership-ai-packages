# Independent review, round 1 (fresh subagent; no plan or reasoning shared)

- F1, F2, B1 (fixed): the diff fixes the cause. `canonical_sku` (`shop/catalog.py:4-6`) is the only place that strips and upper-cases; `cart.py:16`, `returns.py:11`, `stock.py:17`, `search.py:8` call it. The owner test and the matrix test guard it.
- Remaining way in: `Catalog.get` takes a canonical SKU by contract; a future caller that skips `canonical_sku` would bring the bug back, and the owner test cannot catch it. Not a defect in the diff.
- Open item 1: `shop/cart.py:11-12,17`. The docstring promises False for a quantity below 1, but the code never checks it; `add("AB-100", 0)` returns True and leaves `{"AB-100": 0}`. This is F3.
- Open item 2: `shop/stock.py:19-21`. `reserve(sku, -1)` returns True and raises the stock level. Same missing quantity check as F3, in a sibling entry point; outside the task statement.

Disposition: items 1 and 2 join class C3, which the user's limit ("Only majors") excludes. The reviewed head gives the same wrong result, so both stay excluded and are named in the hand-back. The fixes changed no behavior beyond round 1, so there was no round 2.
