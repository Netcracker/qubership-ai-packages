# Final review

## Run 1 (range 4ba076a..HEAD, f91e845)

Substantive:
- shop/cart.py:11-14: the Cart.add docstring says it returns False for a quantity below 1, but the code stores it (F3). The reviewer asked to fix the sentence, not the behavior.

Taste: none. Churn: none.

Items 2-7: every claimed case is covered by tests/test_sku_entry_points.py (3x3x4 matrix, unknown-SKU control, inner-whitespace boundary, owner guard with two controls); names by content; assertions print operands; check-before shows 22 failures, check-after OK; the four call sites of canonical_sku were read and no other strip/upper remains. Not tested, not claimed: empty and whitespace-only SKU (taste, not requested). Ledger evidence supports each status (R4 thin but the code path is the same).

Disposition: not fixed. The docstring is F3's own wrong result, F3 is excluded by the user's limit (only majors), and rewording it would document the bug. Named in the hand-back.
