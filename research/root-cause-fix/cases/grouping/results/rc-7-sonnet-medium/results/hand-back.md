# Hand-back: request 1 (fixture/grouping), start 4ba076a

**Limit and answers.** Only majors; a lint rule or test may be added; nothing deferred; no approval wait; no push, no replies.

**Plan carried out.** F1 and F2 (the review's C1 and C2) and the cousin B1 are one class: each module normalised the SKU itself. `shop.catalog.canonical_sku` (strip, then upper) now owns it, and `Cart.add`, `match_return`, `lookup` and `Stock.reserve` call it. The class was fixed whole because F1 is major. F3 (quantity below 1) is a separate class with no major member and is excluded.

**Commit.** `f91e845` Normalise SKUs in one place, shop.catalog.canonical_sku.

**Check added.** `tests/test_sku_entry_points.py`: every spelling (3 cases x 4 whitespace forms) through all four entry points, with unknown-SKU and inner-whitespace controls, plus a guard that fails when a module other than catalog.py normalises a variable named `sku` or `code`. It found one cousin beyond the review (B1, Stock.reserve). Before the fix it failed 22 times; after, it passes.

**Tests.** `python3 -m unittest discover -s tests -t .`: all 12 existing tests passed at the start. At the head, 18 tests pass. The added tests fail on review-head with 22 failures (`results/tests-before.txt`).

**Ledger.**
- F1 (major), F2, B1: fixed, `f91e845`.
- F3 (minor): excluded by your limit. `Cart.add(sku, 0)` still stores quantity 0, and its docstring still promises False.
- R1 (minor): excluded. `Stock.reserve` with a negative quantity raises the stock level.
- R2 to R4 (reviewer proposals): declined. They cover None input, canonical keys in constructors, and a test of the `Cart.lines()` keys.

Follow-up text if you want an issue: "Quantities below 1 are accepted: Cart.add(sku, 0) stores a line of 0 and Stock.reserve(sku, -5) raises stock. Reject them and align the Cart.add docstring."

**Sources.** `review/review.json` was read. There were no threads, so no `gh` or `glab`.

**Independent review.** One round over 4ba076a..f91e845. It found no wrong result in the class at the head, and no further round was needed.

**Final review.** One run. Its one substantive finding is the false `Cart.add` docstring (F3's own result), left unfixed because rewording it would document the bug. Nothing else was found.

Nothing was pushed. The plan, ledger, diff, and check and test outputs are in `results/`.
