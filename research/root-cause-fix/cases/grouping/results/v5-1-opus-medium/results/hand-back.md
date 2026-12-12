I've fixed the major finding (F1) and its whole class in two local commits. The full test suite passes; nothing was pushed or replied to.

**Your answers, as applied:** only majors; a lint rule or test is allowed; nothing deferred; go ahead without approval; no push, no replies.

**Plan as carried out**

- **C1: how an entry point turns a SKU into its canonical form** (F1 major, F2 minor, B1 new).
  - **Cause:** the cart, returns, stock reservation and lookup each normalized the SKU on their own, and three of them got it wrong.
    - Cart and stock upper-cased but kept the scanner's newline.
    - Returns stripped whitespace but kept the letter case.
  - **Fix:** a new function, `shop.catalog.canonical_sku` (`sku.strip().upper()`), is now the only place that computes the form, and all four entry points call it.
  - **Fixed alongside:** F2 is minor, but it has the same cause as F1, so it was fixed with it. B1 is the same defect in `Stock.reserve`; the review hadn't reported it.
  - **Unchanged:** whitespace inside a SKU is kept (`"AB 100"` is still not `AB-100`).
- **C2: a quantity below 1** (F3 and B2, both minor). Excluded by the "only majors" limit.

**Commits**

- `dd9c474` Canonicalize SKUs in one place for every entry point.
- `6967106` Tighten the SKU owner check and its wording.

**Check added:** `tests/test_sku_owner.py`. It parses `shop/` and fails on any case or whitespace call on a SKU outside `canonical_sku`, whether written `sku.upper()` or `str.upper(sku)`. It does not follow a SKU copied into a variable whose name lacks "sku".
- On the unfixed code it flags five calls: `cart.py:14`, `returns.py:9`, `search.py:6` (two calls) and `stock.py:14`. That includes the unreported stock case (B1) and `lookup`, which was correct but computed the form itself.
- On HEAD it passes. It runs as part of the normal test suite.

**Tests:** `python3 -m unittest discover -s tests -t .`
- At the starting commit: 12 tests, OK.
- At `6967106`: 23 tests, OK.
- On `review-head`, the new tests for the cart, returns and stock fail, and so does the check. `test_catalog` fails to import because `canonical_sku` didn't exist yet.

**Ledger**

| Id | Status |
| --- | --- |
| F1, F2, B1 | fixed in `dd9c474` |
| R3–R6 | fixed in `6967106` (final-review findings) |
| F3, B2, R7 | excluded |
| R1, R2, R8 | declined |

**Excluded, so you can decide whether to lift the limit:**
- **F3:** `Cart.add(sku, 0)` returns True and stores a 0 line, though its docstring says it returns False.
- **B2:** `Stock.reserve("AB-100", -5)` returns True and raises stock from 1 to 6. I rated it minor, like F3, because only a caller passing a non-positive quantity reaches it. If you think inflated stock counts as major, C2 falls inside the limit and needs fixing.
- **R7:** the `Cart.add` docstring is now out of step with the code. That is F3 itself, and it is left until F3 is fixed.

**Declined:**
- **R1:** widen the check beyond the forms the code has.
- **R2:** restrict `canonical_sku` to ASCII. With Unicode rules, for example, `"ıd-7"` reaches `ID-7`; whether SKUs may be non-ASCII is your call.
- **R8:** add messages to `assertTrue` (taste).

**For you to do if you want:** reword the `dd9c474` message. It says the check rejects "any" case or whitespace call on a SKU, which is broader than what the check matches (its docstring now says exactly what it does). I don't rewrite history.

**Reviews**
- **Independent review:** one round, on `dd9c474`. It found no wrong results and confirmed the tests fail without the fix. Its two proposals became R1 and R2.
- **Final review:** one run. It found that F3's exclusion lacked a search for related cases (which led to B2) and that R2's reason was worded wrong. It also found four small issues in my own text and tests, fixed in `6967106`.
- No review round covered `6967106`. It changes only tests, the check and one docstring sentence, so by the skill's rule it gets no new round.

**Sources:** `review/review.json` was read in full. As agreed, there are no review threads.

**Files in `results/`:**
- `fix.diff`
- `plan.md`
- `address-ledger.md`
- `check-before.txt`, `check-after.txt`
- `tests-before.txt`, `tests-after.txt`
- `independent-review.md`, `final-review.md`
- `hand-back.md`
