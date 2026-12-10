# Final review

## Run 1 (3b0c399..ab20313)

Substantive: none.

Taste (not taken):
- tests/test_sku_forms.py:50 empty-string and whitespace-only SKU untested.
- tests/test_sku_forms.py:16 the AST guard lists a narrow set of calls (misses `replace`, `title`, `swapcase`).
- tests/test_sku_forms.py:38 the matrix checks acceptance, not the stored canonical key (`Cart.lines()`, stock state).

Churn: none.

Noted, not requested: the `Cart.add` docstring says a quantity below 1 returns False but the body does not check it. This is F3, excluded by the limit.

Ledger evidence: F1, F2, B1 fixed, supported by the red run at the base (results/check-before.txt) and the passing run after. F3 excluded, consistent with "only majors".
