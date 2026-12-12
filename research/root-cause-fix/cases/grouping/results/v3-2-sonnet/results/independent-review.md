# Independent review

Reviewer: fresh general-purpose subagent. One round; its fixes changed no behavior, so the step ended there.

1. `shop/cart.py:15-16` (F3, excluded): the `Cart.add` docstring promises False for a quantity below 1, but the code never checks it. The same gap is in `Stock.reserve`, `shop/stock.py:17-20` (negative units). Same class as F3.
2. `tests/test_sku_owner.py:8-12`: the guard only flags values whose name contains "sku". `raw.strip().upper()`, `str.upper(sku)` and `re.sub` slip through. A minor limit of the check, not a defect in the shipped code.

Ledger rows F1, F2, B1, B2: the diff resolves the cause, since all four modules call `canonical_sku`. The reviewer could not read the ledger at the path I gave and judged from the commits. Tests: 23 pass.

Disposition: 1 joins excluded class C3 (wrong at review-head already), so excluded. 2 is accepted as a heuristic limit that the behavioral matrix backs up.
