# Final review

## Run 1 (reviewed commit 0fd47c0)

Run by a fresh general-purpose subagent with the `final-review` skill, given the task statement, the ledger, and the
class K1 (rule, layer, combinations).

Substantive:

1. `shop/cart.py:14`: the `Cart.add` docstring says it returns False "for an unknown SKU or a quantity below 1". The
   body never checks `quantity`, so `add("AB-100", 0)` or `add("AB-100", -3)` returns True and changes the line.
   Request: cut "or a quantity below 1".
2. `tests/test_cart.py:31`, `tests/test_returns.py:22`, `tests/test_stock.py:23`, `tests/test_search.py:23`: the
   empty partition is not tested. The scanner can send a bare `"\n"`, and `""` is possible too; none of the
   "unmatched" loops include either. Request: add `""` and `"\n"` to the four `*_differs_inside` loops.

Taste:

3. `tests/test_cart.py:27`: the cart loop rebuilds the `setUp` fixture literal; a small `_new_cart()` helper shared with
   `setUp` would keep it in one place.
4. Two blank lines inside a class before each new test block (pycodestyle E303), in the four entry-point test files.
5. `tests/test_sku_canonical_form.py:11-13`, `:40`: the guard's method set leaves out `title`, `capitalize`,
   `swapcase`, and `replace`, and it uses `glob("*.py")` rather than `rglob`, so it would miss a subpackage.
6. The earlier single-input tests are subsumed by the new loops and could be removed.

Ledger rows: F1, F2, B1 fixed (hunks and tests named); F3 excluded by "Only majors.". Class K1: no place outside
`shop.catalog.canonical_sku` decides the property; the tests cover every entry point by every input form, plus the
inside-whitespace and longer-SKU controls.

### What was done

- 1 joins the excluded class C3 (ledger F4): the same defect as F3, already at `review-head`. Not changed.
- 2 fixed in fc664b5 (ledger F5). Tests only, no behavior change, so no second run was owed.
- 4 fixed in fc664b5, since the blank lines were in this run's own new code.
- 3, 5, 6 are taste and were left as they are.
