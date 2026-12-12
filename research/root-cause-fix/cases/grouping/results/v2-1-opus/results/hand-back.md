F1, the only major, is fixed, and so is F2, which turned out to share its cause. Each entry point built the canonical SKU on its own. The new `shop.catalog.canonical_sku` now owns that form: it strips surrounding whitespace and upper-cases. The cart, returns, stock, and lookup all call it. The fix is one commit, `f639436`, on top of `review-head`. All 20 tests pass. Nothing was pushed and no replies were posted.

**What you told me:** the limit was "Only majors." Nothing was deferred, a check or test was allowed, and the plan went ahead without waiting for approval. The review raised no questions about intent.

**The plan as carried out:**
- **A, the canonical form of a SKU (F1 major, F2 minor, B1 cousin):**
  - **Why F2 joined:** the review's C1 and C2 had one cause, so they merged into A. Since F1 brings A inside the limit, F2 is fixed with it.
  - **The fix:** the one owner is `canonical_sku`. Its shape is `removes_cause`.
  - **Cousin:** the search found B1, which was not reported. `Stock.reserve` upper-cased but did not strip, so a scanned SKU reserved nothing. It is fixed with the class. `lookup` was already right and now calls the owner too.
- **B, a cart quantity below 1 (F3 minor):** excluded by "Only majors."
- **D, the `lookup` docstring (from final-review):** fixed. It changes no behavior.

**The check:** `tests/test_sku_owner.py` runs in the normal test command.
- **What it flags:** any call of `upper`, `lower`, `casefold`, `strip`, `lstrip`, or `rstrip` on a name that is `sku` or ends in `_sku`, anywhere under `shop/` except inside the top-level `canonical_sku`.
- **On `review-head`:** it fails with one diagnostic for each place that normalizes a SKU itself: `cart.py:14` (F1), `returns.py:9` (F2), `stock.py:14` (B1), and `search.py:6` (lookup).
- **After the fix:** it passes.

**The new tests:** `tests/test_sku_entry_points.py` runs each of the four entry points over 8 accepted forms and 4 forms that must match nothing. For the cart it also checks the lines stored, and for stock the units left. On `review-head`, 13 of its subtests fail.

**Ledger:** 37 rows, in `results/address-ledger.md`.
- **Fixed:** F1, F2, B1, and every later finding of class A.
- **Excluded by your limit:** F3, plus R1.1, a later finding in its class. `Cart.add`'s docstring still promises False for a quantity below 1, and that sentence was already at `review-head`. If you want it fixed, rerun with a wider limit.
- **Disputed, with evidence in the ledger:** R1.2, R1.4, R4.1, FR2.T2, FR3.T1, FR3.T2. They are either nits or out-of-reach forms that no code in `shop/` has.

**Independent review:** five rounds, each by a fresh general-purpose subagent (`cross-review` is not installed).
- **Round 2:** found a major regression in my round-1 change to the guard. It stopped seeing closures over `sku`.
- **Rounds 2 and 3:** kept finding new inputs on how the guard resolved scopes. Instead of patching each one, I took the scope decision out of the guard, and it now matches by name.
- **Rounds 4 and 5:** found only docstring and test-control nits, which are fixed.

**Final-review:** three runs.
- **Run 1:** three substantive findings: the guard docstring's wording, assertions that never printed the value returned, and a wrong ledger cell.
- **Run 2:** two: cart and stock were tested only through their return values, and `lstrip` had no test.
- **Run 3:** one: the `lookup` docstring.

All were fixed. The last fix changes no behavior, so there is no fourth run. Run 3's verdict is that every ledger row has a disposition and nothing outside `canonical_sku` decides the canonical form.

Files are in `results/`:
- `fix.diff`
- `plan.md`
- `address-ledger.md`
- `check-before.txt`
- `check-after.txt`
- `tests-before.txt`
- `workers.txt` (none)
- `independent-review.md`
- `final-review.md`
- `hand-back.md`
