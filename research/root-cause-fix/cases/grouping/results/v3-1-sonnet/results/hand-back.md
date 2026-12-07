Cart, returns, stock reservation and item lookup now accept a SKU in any letter case with surrounding whitespace, including the scanner's trailing newline. All 15 tests pass.

**Limit:** only majors. Nothing deferred. No questions were open, and nothing was pushed or replied to.

**Class C1: SKU canonical form (F1 major, F2 minor, cousin B1).** Four entry points each computed the form on their own, and each got it partly wrong:
- `Cart.add` kept the newline (F1).
- `match_return` kept the letter case (F2).
- `Stock.reserve` kept both. This one had no finding (B1).
- `lookup` was already right.

F2 is a minor, but it shares F1's cause, so it was fixed with the class. The fix is one owner, `canonical_sku` in `shop/catalog.py`, which all four now call (`removes_cause`).

**Check.** `tests/test_sku_forms.py` runs every entry point over 7 SKU forms and two negative inputs (an inner space and an unknown SKU). It also has a guard that fails on upper/lower/casefold/strip calls in `shop/` outside `catalog.py`. On the unfixed code it failed 13 times (`results/check-before.txt`). After the fix it passes (`results/check-after.txt`). On `review-head` the new tests also fail 13 times (`results/tests-before.txt`).

**Reviews.** The independent review took one round, run by a fresh subagent. It found the guard too narrow, and I widened it. Its other finding was the `Cart.add` docstring, which is F3's defect. final-review found nothing substantive.

**Excluded by "only majors" (class C3):**
- F3: `Cart.add` accepts a quantity below 1.
- R1: the `Cart.add` docstring wrongly promises False for that case.
- B2: `Stock.reserve` accepts `units < 1`, and a negative count raises stock. This one is a cousin of F3 that I found. It may deserve major severity. Say if you want it fixed in another run.

Files are in `results/`. The plan and ledger are copied from the address-review directory, which sits under `$XDG_CACHE_HOME`.
