# Hand-back, request 1 (local, fixture/grouping)

**Limit and answers.** Only majors. A lint rule or a test may be added. Nothing deferred. No wait for approval. No push, no replies.

**Plan carried out.** One class, C1: four modules each worked out a SKU's canonical form, and two got it wrong. `shop/sku.py` `canonical(sku)` now owns it (strip, then upper case), and `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` call it. The fix is `removes_cause`. `lookup` was right and now calls the owner too.

**Commits** (on `main`, start `65bb1fa`):
- `29c4651` Compute a SKU's canonical form in one place (F1, F2, B1, and the check)
- `a852630` Put two blank lines before the test entry point (wording only)
- the last commit: a test that an inner-space SKU matches no order line

**Check added.** `tests/test_sku_owner.py` parses `shop/*.py` and fails on a `strip`, `upper`, `lower`, or `casefold` call outside `shop/sku.py`. On the unfixed code it flagged cart, returns, search, and stock (`results/check-before.txt`); after the fix it passes (`results/check-after.txt`). It found one cousin beyond the review: B1, `Stock.reserve` kept the scanner's newline.

**Tests.** `python3 -m unittest discover -s tests -t .`: 33 tests pass on HEAD. Nothing failed at the start (12 passed). Against `review-head`, the added and changed tests give 10 failures and 1 error (`tests.test_sku` cannot import `shop.sku`), shown in `results/tests-before.txt`.

**Ledger.**
- F1 (major) fixed, `29c4651`.
- F2 (minor) fixed in the same class, `29c4651`.
- B1 (minor, cousin of F1) fixed, `29c4651`.
- F3 (minor): `Cart.add("AB-100", 0)` returns True and stores quantity 0, against its docstring. Excluded by your limit, "Only majors." It is still there, and the `Cart.add` docstring is wrong until it is fixed.
  Follow-up text if you want an issue: "Cart.add accepts a quantity below 1: add(sku, 0) returns True and stores a line of 0; the docstring says it returns False and adds nothing."

**Sources.** `review/review.json` was the only source. There were no threads, and I ran no `gh` or `glab`.

**Independent review.** One round over `65bb1fa..29c4651`: no wrong results. I took one proposal (blank lines). I did not take two: widening the check beyond method calls, and canonicalizing keys when a `Catalog` or `Stock` is built. No second round: no later fix changed behavior.

**Final review.** One run over `65bb1fa..a852630`. It found F3 (known, excluded) and the missing `match_return` inner-space test, which I then added. I did not rerun it, since a test this run added gets no new round. The row evidence supports every status.

Files are in `results/`: `fix.diff`, `plan.md`, `address-ledger.md`, `check-before.txt`, `check-after.txt`, `independent-review.md`, `final-review.md`, `tests-before.txt`, `tests-after.txt`, and this file.
