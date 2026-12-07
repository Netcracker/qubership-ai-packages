# Independent review, round 1 (fresh subagent, no cross-review skill installed)

No new findings. Tests pass (18 run, OK at that time).

- F1, F2, B1: the diff fixes the cause. `canonical_sku` (`shop/catalog.py`) is the one normalizer; Cart.add, match_return, Stock.reserve and lookup call it.
- F3 still stands but is excluded by the "only majors" limit. `Cart.add` accepts a quantity below 1 and its docstring says otherwise. `Stock.reserve` has the same gap: a negative `units` raises stock instead of returning False (recorded as B2).
- Not a finding: `Catalog.get` takes only canonical SKUs; the AST test would not catch a future caller that passes a raw SKU to `get`.

Stopped after round 1: no finding accepted.
