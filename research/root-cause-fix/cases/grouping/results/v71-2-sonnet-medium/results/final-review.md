# final-review

## Run 1 (range 6b62609..a2c66f6)

Substantive:
1. `shop/cart.py:11-14`: the `Cart.add` docstring claims a quantity below 1 returns False; the code never checks it (`add('AB-100', -1)` returns True). This is F3, excluded by the "only majors" limit. Ledger R1.
2. `tests/test_stock.py`, `tests/test_search.py`: no test for an empty or whitespace-only SKU, inner whitespace, or an unknown SKU through `reserve` and `lookup`. Ledger R2, fixed after the run.

Taste:
- No padded-lowercase stock case. Ledger R3, declined.

Ledger rows: F1, F2, B1 supported by their evidence (tests fail at the base, pass at the head); F3 exclusion holds, though the reviewer doubts "minor" since a negative quantity corrupts the cart. Also noted: `Stock.reserve` accepts units below 1 (ledger R5, excluded).
Items 3a, 4, 5, 7 (other than R5): none.
