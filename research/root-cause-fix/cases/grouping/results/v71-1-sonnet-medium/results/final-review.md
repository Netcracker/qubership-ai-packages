# final-review, run 1 (range 4b6e09e..fef92f1)

Evidence of every ledger row supports its status. The review ran while a6c5271 was HEAD and read fef92f1 at the end.

Substantive:
- shop/cart.py:15: the Cart.add docstring promises False for a quantity below 1; the code does not (F3, excluded by "only majors"). Now ledger row B2, open, in the hand-back.
- Commit a6c5271's message says "Stock.reserve did neither strip", which reads as false (the base upper-cased). Commit history is not rewritten; named in the hand-back.

Taste:
- canonical_sku's first sentence does not state the result (stripped, upper case).
- The forms test does not assert the stored canonical key for scanner forms.
- Old per-module cases overlap the new forms test.
- assertTrue message repeats the subTest values; bool helpers hide the returned value.
- No red run for the fef92f1 widening of the check.

The ledger evidence for F1, F2, B1 named "HEAD commit"; corrected to a6c5271.
