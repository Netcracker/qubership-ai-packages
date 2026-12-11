# final-review, run 1 (range f9d42e8..2f51db7)

Substantive: none. Taste: no cases for an empty or whitespace-only SKU or for `"AB- 100"` staying distinct; tests assert only a boolean, not the canonical key a cart line or stock decrement lands under. Churn: none.
Ledger evidence: F1, F2, B1 fixed and supported by `results/check-before.txt` (11 failures on base) and `results/check-after.txt`; F3 excluded by the user's limit. No row open or unsupported.
Items 1-8: comments consistent (the carried-over `Cart.add` docstring sentence on quantity below 1 is F3, excluded); named cases covered, control present; names by content; failures print operands; red on base shown; no sibling left; no member with 3+ added cases.
