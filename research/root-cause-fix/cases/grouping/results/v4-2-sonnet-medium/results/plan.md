# Plan, request 1 (limit: majors only)

## C1: how a SKU is canonicalized
**Rule.** Every entry point that takes a SKU from a person or a scanner (cart, return, stock reservation, item lookup) treats it as the canonical SKU: surrounding whitespace removed, upper case.
**Findings.** F1 (major), F2 (same decision, minor; fixed with the class), cousin B1 (`Stock.reserve` keeps the newline).
**Change.** `catalog.canonical_sku(sku)` strips and upper-cases; `Cart.add`, `Stock.reserve`, `match_return`, `search.lookup` call it and lose their own normalizing. `removes_cause`.
**Layer.** One owner (layer 2). A type does not apply: a SKU is a plain `str` passed by callers.
**Cousins.** Searched `shop/` for strip/upper: cart (no strip), stock (no strip), returns (no upper), search (right). Tests and README: no other callers.
**Axes.** Entry point (4) x form (canonical, lower, mixed, newline, padded, lower+newline, lower+padded).
**Tests.** `tests/test_sku_forms.py::SkuFormsTest`, one subtest per combination.
**Boundary.** An unknown SKU ` zz-9\n` is still rejected by each entry point (a fix that accepted anything would pass the forms).
**Check.** `SkuOwnerTest` (AST walk of `shop/`, fails on a strip/upper/lower call on `sku`/`code` outside `catalog.py`); control: `name.strip()` is unflagged. Runs in the unittest command. Covers C1.
**Replaces.** Nothing; earlier fixes of this property: none.

## C3: Cart.add quantity below 1
Excluded by the limit (minor only); not planned.
