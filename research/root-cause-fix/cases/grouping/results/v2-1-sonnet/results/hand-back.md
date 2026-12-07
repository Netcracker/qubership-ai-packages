Addressed the review with the limit "only majors"; no questions were open and no workers were used. Committed locally, nothing pushed, no replies.

**Plan.** F1 (major) and F2 (minor) share one cause: the canonical SKU form (strip and upper-case) was computed separately in cart, returns, stock and search, and no copy did both. They are one class, C1. The fix is one owner, `shop/sku.py: canonical`, called by `Cart.add`, `match_return`, `Stock.reserve` and `lookup`.

**Check.** `tests/test_sku.py` has a table of site x input form (canonical, lower, scanned, padded lower) and an AST test that fails on any `.strip()` or `.upper()` in `shop/` outside `sku.py`. On the unfixed code it failed on 6 combinations and the AST test (`results/check-before.txt`); it passes after (`results/check-after.txt`). It found a cousin the review missed: `Stock.reserve` also failed on a scanned SKU (B1, fixed).

**Ledger.**
- F1: fixed.
- F2: fixed, same class.
- B1: fixed (stock cousin).
- F3 (quantity below 1): excluded by "only majors". It is still open in the code.
- B2: excluded. The `Cart.add` docstring still says a quantity below 1 returns False, which is F3's defect. It will stay wrong until F3 is fixed; say if you want the quantity check, or the clause dropped.

**Reviews.** Independent review: one fresh-subagent round, no major findings (it only re-found F3). Final-review: one run. It had one substantive finding, the B2 docstring (excluded as above), and some test-style suggestions I did not take. The full suite passes (17 tests).
