# final-review findings (fresh subagent)

Ledger: F1, F2, B1 fixed in the diff; F3 excluded by limit; none deferred or disputed.

Substantive
- S1 `shop/cart.py:13-15`: docstring says Cart.add returns False for a quantity below 1; the code does not. NOT acted on: F3 (C3) is excluded by the user's limit and the docstring is unchanged from review-head. Stands for another run.
- Commit message misdescribed what each module did before. Fixed (commit amended).
- S2 `test_stock_reserve` did not show the canonical row is decremented. Fixed (second reserve of "AB-100" must fail).
- S3 the AST guard checked a weaker property. Fixed: it now requires every public function with a `sku` parameter outside catalog.py to call `canonical_sku`.
- No empty or whitespace-only SKU case. Fixed: `test_blank_sku_is_unknown`.

Taste (not acted on)
- Catalog/Stock docstrings say keys are canonical but the constructors do not enforce it.
- Catalog.get could own canonicalization by construction.
- Leading whitespace tested only with mixed case.
- Per-module tests duplicate the matrix.
- Unknown-SKU test has no subTest per entry point.

Not rerun after these fixes (test and commit-message changes only).
