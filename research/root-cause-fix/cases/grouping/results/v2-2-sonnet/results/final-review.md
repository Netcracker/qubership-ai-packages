# Final review, run 1 (fresh subagent)

Ledger: F1, F2, B1 fixed (hunks and `test_every_entry_point_accepts_every_form`); F3 excluded by "Only majors". No row unanswered.

C1: no place outside `catalog.canonical_sku` decides the property (`git grep` of strip/upper/lower in `shop/` finds only `catalog.py:6`). The matrix test covers 4 entry points x 5 forms plus inner whitespace as the boundary.

Substantive
1. `shop/cart.py:13`: the docstring says `add` "Returns False, and adds nothing, for ... a quantity below 1", but the code has no such check; `add("AB-100", 0)` and `add("AB-100", -5)` return True. No test covers it. This is F3, excluded by the limit. Request: delete the clause, or accept the F3 fix.

Taste
2. `shop/catalog.py:10`: the class docstring says a SKU is "stored in its canonical form", but `Catalog.__init__` stores keys as given.
3. `tests/test_sku_forms.py`: the matrix has no empty or whitespace-only SKU and no unknown SKU across entry points.
4. `tests/test_canonical_sku_owner.py:10`: the detector watches only `.strip()` and `.upper()`; a `.lower()`, `casefold`, `replace` or `re.sub` copy would pass.

Churn
5. The per-module tests overlap the matrix test.

Disposition: finding 1 is the F3 class, excluded by the user's limit; the sentence is in the reviewed head. Not rerun, since nothing changed after this review.
