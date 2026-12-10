# Hand-back, local://fixture/grouping/1

**Limit and answers.** Only majors; a lint rule or test is allowed; nothing deferred; go on without approval; no push, no replies.

**Plan as carried out.** One class, C1: the four entry points each read a SKU their own way (F1 `Cart.add` kept the newline, F2 `match_return` kept the case, B1 `Stock.reserve`, found by the cousin search, kept the newline). F2 is minor but has the same cause as F1, so the class was fixed whole. `shop/sku.py` `canonical_sku` (strip, upper case) now owns the property, and cart, returns, stock, and search call it. Whitespace inside a SKU is kept: "AB 100" still does not match "AB-100".

**Commit.** `5053e93` Read a SKU through one owner in cart, returns, stock, and search.

**Check added.** `tests/test_sku_owner.py` fails on any `.strip()` or `.upper()` call in `shop/` outside `sku.py`. On the unfixed code it flagged five calls: cart.py:14, returns.py:9, search.py:6 (twice), stock.py:14. It passes now. It is a narrow check: `.lower()`, `casefold`, `lstrip`, or a regex would not be flagged.

**Tests.** `python3 -m unittest discover -s tests -t .` passes on HEAD (16 tests). Nothing failed at the start. The new tests against `review-head` fail with 11 failures (`results/tests-before.txt`).

**Ledger.**
- F1, F2, B1: fixed (`5053e93`).
- F3 (minor): excluded by your limit. `Cart.add("AB-100", 0)` still returns True and stores quantity 0, against its docstring. Follow-up text if you want it filed: "Cart.add accepts a quantity below 1; reject it and return False as the docstring says."
- P1 (raise a clear error on non-string input) and P2 (canonicalize keys inside `Catalog` and `Stock`): proposals from the independent review, declined because they fix no wrong result and you asked for majors only.

**Sources.** `review/review.json` was read. There are no threads.

**Independent review.** One round, over 19a3ace..HEAD. It found no wrong result and two proposals (P1 and P2). Its findings are in `results/independent-review.md`.

**Final review.** One run. It found no findings and no unsupported row. Its taste notes are in `results/final-review.md`.
