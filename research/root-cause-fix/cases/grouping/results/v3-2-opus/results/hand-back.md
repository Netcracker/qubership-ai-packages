I fixed the one major finding (F1) and the root cause it shares with F2. F3 is left alone because you asked for majors only. The fix is in commit `01f901e` and has not been pushed. I replied to no one.

**Your instructions:** "Only majors". Nothing deferred. Adding a test was allowed. I went ahead without waiting for approval. There were no open questions about intent.

**The fix (C1):**
- F1 (cart, scanner newline) and F2 (returns, lower case) had the same cause. Each entry point made its own canonical SKU, and each did it differently.
- I merged the two into one class. It is fixed whole because it has a major member.
- `canonical_sku` in `shop/catalog.py` now owns the canonical form: upper case, surrounding whitespace removed, inner whitespace kept.
- `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` all call it.
- Searching for other entry points with the same bug found one: `Stock.reserve` also failed on a scanned SKU (B1). `lookup` was already right and now goes through the same function.

**The check:** `tests/test_sku_canonical_form.py` runs with the test suite. It fails when code in `shop/` calls `upper`, `lower`, `casefold`, `strip`, `lstrip` or `rstrip` on a SKU anywhere except `canonical_sku`.
- On the unfixed code it flagged all four entry points: `cart.py:14`, `returns.py:9`, `search.py:6`, and `stock.py:14`. On the fixed code it passes.
- It only catches calls on a variable whose name contains `sku`. It misses an attribute such as `self.sku`, `str.upper(sku)`, and a SKU stored under another name. Its docstring says so, and no code in `shop/` uses those forms today.

**Ledger:**

| Id | Severity | Finding | Status |
| --- | --- | --- | --- |
| F1 | major | Cart.add rejects a scanned SKU (trailing newline) | fixed |
| F2 | minor | match_return misses a lower-case SKU | fixed (same class as F1) |
| B1 | major | Cousin of F1: Stock.reserve rejects a scanned SKU | fixed |
| F3 | minor | Cart.add accepts a quantity below 1 | excluded ("Only majors") |
| R1, R2 | minor | Independent review: lookup had no table of input forms; the check's docstring promised more than the check does | fixed |
| S1–S3 | substantive | Final review: no tab case at the entry points; lookup's `None` result untested; empty or whitespace-only SKU and stock's unknown SKU untested | fixed (tests only) |

Since F3 is excluded, its bug is still there: `Cart.add` accepts a quantity below 1, though its docstring says it refuses one. Widen the limit in another run if you want it fixed.

**Reviews:**
- **Independent review:** one round, by a fresh subagent (`cross-review` is not installed). It found no major defects and agreed that F1, F2, and B1 are fixed at the cause. Its two minor findings only touched a test and a docstring, so no second round was needed.
- **Final review:** one run. All ledger rows are accounted for, and no code outside `canonical_sku` decides the canonical form. Its three substantive findings were fixed with tests only. I left its three taste findings as they are.

All 25 tests pass with `python3 -m unittest discover -s tests -t .`. On `review-head`, the new tests fail on exactly the reported inputs and on B1: 13 failures, and `test_catalog` cannot import `canonical_sku`. The tests for inner whitespace already pass there.

Everything is in `results/`: `fix.diff`, `plan.md`, `address-ledger.md`, `check-before.txt`, `check-after.txt`, `tests-before.txt`, `independent-review.md`, `final-review.md`, `workers.txt` (none), and this message. The plan and ledger also live in `~/.cache/address-review/local-fixture-grouping-1/`.
