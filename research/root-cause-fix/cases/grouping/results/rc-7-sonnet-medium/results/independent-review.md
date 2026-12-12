# Independent review

## Round 1 (range 4ba076a..f91e845)

Reviewer's findings, as given:

- cart.py:14 (major, F1): Cart.add("AB-100\n") returned False at 4ba076a. Fixed at HEAD.
- returns.py:12 (minor, F2): match_return with "ab-100" returned None at 4ba076a. Fixed at HEAD.
- stock.py:15 (minor, B1): Stock.reserve("AB-100\n", 1) returned False at 4ba076a. Fixed at HEAD.
- cart.py:15-17 (minor, F3, excluded on purpose): quantity 0 or negative is stored and True returned; the docstring at cart.py:11 is false.
- stock.py:19-22 (minor, not in the ledger): reserve(sku, -5) raises the level; reserve("unknown", 0) returns True.
- No wrong result left in the SKU class at HEAD. No place in shop/ other than catalog.py:21 decides SKU canonicalisation.
- Fixed rows: the rule holds on all paths in reach; the matrix fails without the fix (18 matrix + 4 guard failures at 4ba076a); lookup was already correct. The guard only sees variables named sku or code; the matrix is the real check.

Proposals: canonical_sku raises on None or non-string; canonicalise keys in Catalog/Stock constructors; test that Cart.lines() keys are canonical.

Outcome: no new defect. Stock quantity: excluded (R1). Proposals declined (R2-R4). No second round.
