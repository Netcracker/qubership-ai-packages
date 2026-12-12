Addressed with the limit "only majors". Nothing pushed, nobody replied to.

- **Plan.** F1 (major) and F2 (minor) have one cause: four entry points each canonicalize a SKU on their own, and each missed a step. They are class C1, fixed whole. `shop/sku.py:canonical_sku` now owns the canonical form, and `Cart.add`, `match_return`, `Stock.reserve` and `lookup` call it. `removes_cause`.
- **Cousin.** `Stock.reserve` did not strip the SKU (B1); fixed with the class.
- **Check.** `tests/test_sku_owner.py` fails on any strip/upper-style call in `shop/` outside `shop/sku.py`. `tests/test_sku_entry_points.py` runs 4 entry points x 6 input forms plus unknown, empty and inner-whitespace controls. On `review-head` the new tests fail (10 failures, `results/check-before.txt`); after the fix the whole suite passes (`results/check-after.txt`).
- **Excluded.** F3 (`Cart.add` accepts a quantity below 1) is outside the limit and unfixed. The `Cart.add` docstring still says a quantity below 1 returns False, which is false until F3 is fixed. Widen the limit in another run to fix it.
- **Reviews.** Independent review: 1 round, fresh subagent, no findings. Final-review: fresh subagent; I acted on its test findings (empty SKUs, wider guard, subTest) and left the F3 docstring finding as excluded. I did not rerun final-review after those test-only edits; the suite passes.
- **Workers.** none.
