The review is addressed. The one major finding (F1) is fixed at its cause, along with the minor F2 that shares it and an unreported cousin (B1). The fix is in 11 commits on `main`, not pushed, and the tests pass (20 tests).

**Your limit and answers.** "Only majors"; adding a test was allowed; nothing deferred; no waiting for plan approval; no push and no replies. No questions about intent came up.

**What was fixed.** The review filed F1 (major) and F2 (minor) as separate classes, but they have one cause, so I merged them into class A1. Each entry point built the canonical SKU on its own. `Cart.add` upper-cased the SKU but kept the scanner's newline, and `match_return` stripped it but kept the letter case. Since A1 contains a major, the whole class was fixed, F2 included.
- **Where the rule lives now:** one function, `shop.catalog.canonical_sku`, which strips surrounding whitespace and upper-cases. `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` all call it.
- **What else the search found:** `Stock.reserve` had the same newline bug and nobody had reported it (B1, fixed). `lookup` was already correct and now uses the shared function too.

**Tests and the check.**
- **Check:** `tests/test_sku_owner.py` fails when any code in `shop/` strips or changes the case of a SKU outside `canonical_sku`. On the reviewed head it reports five places: cart, returns, stock, and two calls in search. After the fix it passes. It runs with the normal test command.
- **Behaviour tests:** each entry point's test file runs 7 typed or scanned forms of a SKU and 4 inputs that must stay unknown. The forms live in `tests/sku_forms.py`, and the 4 unknown inputs are chosen so a fix that strips too much would fail them.
- **On the reviewed head:** these tests give 12 failures, in `results/tests-before.txt`.

**Excluded by "Only majors".** These stay as they are. Widen the limit in another run if you want them fixed:
- **F3:** `Cart.add` accepts a quantity below 1.
- **R2-1:** the `Cart.add` docstring says it doesn't (part of F3).
- **B2:** `Stock.reserve` accepts units below 1, and a negative count adds stock. Final review found this. It is minor as filed, but it can corrupt stock levels, so it is worth a look.

**Reviews.**
- **Independent review:** five rounds, each by a fresh subagent; the skill caps it at five. Two findings were not about the check: duplicated tests (fixed later) and the F3 docstring (excluded). All the others were about what the check can see, not about the shop code, and I fixed each as it came. Two remain disputed, with reasons in the ledger: a `str` method passed as a value, and over-reporting on values derived from a SKU.
- **Final review:** six runs. Acting on its findings moved the form tests beside each unit's tests, made the boundary rows able to fail, and reworded docstrings. The last run has no substantive findings; two taste notes remain.

Every row is in the ledger: 23 fixed, 3 excluded, 2 disputed.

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
