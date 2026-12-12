# Hand-back, request 1

**Limit and answers.** Only majors; a lint rule or test may be added; nothing deferred; no pause for approval; no push, no replies.

**Plan carried out.** One class, C1 (F1 + F2 + cousin B1): the code that puts a SKU into canonical form was copied into four modules, each different. `shop.catalog.canonical_sku` (strip, upper case) now owns it; `Cart.add`, `match_return`, `Stock.reserve` and `search.lookup` call it. `tests/test_sku_canonical.py` fails on any other module in `shop/` that strips or changes case of a string. F2 is minor but is in the same class as F1, so it was fixed whole.

**Commits.** a2c66f6 (the fix, tests and check); a second commit adds boundary tests from the final review.

**Check.** Before the fix it failed for cart, returns, search and stock (`results/check-before.txt`); after, it passes. Cousin found: `Stock.reserve` ignored whitespace (fixed). The check bans every strip/case call in `shop/`, not only on SKUs; narrow it when other string handling is needed.

**Tests.** `python3 -m unittest discover -s tests -t .`: nothing failed at the start (12 tests); at HEAD, 24 tests pass. The new and changed tests fail against `review-head` (`results/tests-before.txt`).

**Ledger.** F1, F2, B1, R2 fixed. Excluded by the limit: F3 (`Cart.add` accepts a quantity below 1; its docstring says otherwise, and a negative quantity corrupts the cart, so you may want to raise it above minor), R1 (that docstring), R5 (`Stock.reserve` accepts units below 1). Declined: R3, R4 (`Catalog.__init__` does not canonicalize its keys). Follow-up text for F3/R5: "Reject a quantity below 1 in `Cart.add` and `Stock.reserve`; fix the `Cart.add` docstring."

**Sources.** `review/review.json` only; no threads.

**Reviews.** Independent review: 1 round, no major findings (proposals R4 and the broad check). final-review: 1 run; R1 and R5 excluded, R2 fixed afterwards by tests only, so it was not rerun. The rows written after its run are R2-R5, with R2's evidence in the second commit's tests.
