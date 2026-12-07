# Hand-back

Limit: only majors. No question about intent was open. Nothing deferred; nothing pushed; no replies.

**Plan.** F1 (major, `Cart.add` rejects a scanned SKU) and F2 (minor, `match_return` ignores letter case) have one cause: four entry points each strip and upper-case a SKU on their own, and two of them miss a step. I merged them into one class, C1, and fixed it whole. The cousin search found `Stock.reserve` with the same defect as F1 (row B1, major). Layer: one owner, `catalog.canonical_sku`; `Cart.add`, `Stock.reserve`, `match_return` and `lookup` call it.

**Check.** `tests/test_canonical_sku_owner.py` fails on any `.strip()` or `.upper()` call in `shop/` outside the owner. On the unfixed code it flagged cart.py, returns.py, search.py and stock.py (`results/check-before.txt`); it passes on the fix (`check-after.txt`). `tests/test_sku_forms.py` runs every entry point against five input forms, with inner whitespace as the boundary. 13 cases failed on `review-head` (`tests-before.txt`); all 17 tests pass now.

**Ledger.**
| Id | Status |
| --- | --- |
| F1 | fixed |
| F2 | fixed (same class as F1) |
| B1 | fixed (cousin of F1: `Stock.reserve`) |
| F3 | excluded, "Only majors" |

**Excluded and still standing.** F3: `Cart.add(sku, 0)` returns True and stores a line of 0, against its docstring. Both reviews also named the docstring as a false claim, and the independent reviewer found the same missing check in `Stock.reserve(sku, -1)`, which raises the stock level. Widen the limit in another run if you want these fixed.

**Reviews.** Independent review: one round, a fresh subagent, which found no defect in the C1 fixes. Final-review: one run, with the F3 docstring as its only substantive finding. It is excluded with its class. Taste findings left alone: `Catalog` docstring wording, no empty-SKU case in the matrix, and a detector that watches only strip and upper.
