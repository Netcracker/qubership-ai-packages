The major finding is fixed. F1 and the minor F2 had the same cause: each entry point turned the SKU into its canonical form on its own, and three of the four got it wrong. Stock reservation had the same bug, and the review had not reported it.

**Your limit and answers:** majors only; a lint rule or test may be added; nothing deferred; proceed without approval; no push and no replies.

**What changed**
- New owner `shop.sku.canonical_sku`: it strips surrounding whitespace and upper-cases the SKU. `Cart.add`, `match_return`, `Stock.reserve` and `lookup` now all call it.
- F2 is minor, but it has F1's cause, so it was fixed with F1.

**Commits** (nothing pushed)
- `e5aa3fe`: the fix and its tests.
- `e3575c7`: a clearer summary line for `canonical_sku`, direct tests of it, and messages on two assertions.

**Check:** `tests/test_sku_owner.py` fails when code outside `shop/sku.py` calls `strip`, `upper` or a similar method on a variable named for a SKU. It runs in the normal unittest discovery.
- At review-head it flags five calls: `cart.py:14`, `returns.py:9`, `search.py:6` (two calls) and `stock.py:14`.
- It passes now.
- It found the unreported stock-reservation bug, B1. The `search.py` calls were correct, and they moved to the owner.

**Tests:** `python3 -m unittest discover -s tests -t .`
- At HEAD: 25 tests, OK. At review-head nothing failed (12 tests).
- My new tests run against review-head's code: 10 failures and 1 error. The error is `test_sku` failing to import `shop.sku`, which does not exist there.

**Ledger**
- **Fixed:** F1 (major), F2 (minor), B1 (major, rated here).
- **Excluded under your limit:** F3, minor. `Cart.add(sku, 0)` returns True and stores quantity 0, although its docstring promises False. Follow-up to file: "`Cart.add` accepts a quantity below 1: `add('AB-100', 0)` returns True and stores `{'AB-100': 0}`; it should return False and add nothing, as its docstring says."
- **Declined proposals:**
  - Widen the check to SKU values stored under other names (no such code exists).
  - Canonicalize stored keys (outside the task: stored SKUs are canonical by contract).
  - Share the copied test table across files.

**Independent review:** one round, over `954889c..e5aa3fe`. It found no wrong results, confirmed each test fails without the fix, and found no place outside the owner that still decides the canonical form.

**Final review:** one run, with five substantive findings.
- Fixed:
  - the ambiguous summary line of `canonical_sku`;
  - the plan named test files that did not exist (owner tests added, record corrected);
  - no test for a scanned empty line;
  - the plan's results path was unclear.
- The fifth is F3 again, so it stays excluded.
- It also raised two taste findings. I added the missing assertion messages and declined sharing the copied test table.
- These changes only touch tests, docs and the record, so no new review round followed. Rows V1–V7 were written after the final review, and their evidence is `e3575c7` and the passing suite.

All sources could be read. Everything is in `results/`: the diff, plan, ledger, check output before and after, both review reports, and test output before and after.
