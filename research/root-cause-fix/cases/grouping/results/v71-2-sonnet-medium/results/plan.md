# Plan, request 1

## C1: a SKU is canonicalized in one place
**Rule.** Every entry point that takes a SKU from a person or scanner maps it to the canonical form (stripped, upper case) before it reads the catalog, stock or an order line.
**Findings.** F1, F2 (merged: one faulty decision, four copies of the normalization).
**Change.** `catalog.canonical_sku` is the one definition; `Cart.add`, `match_return`, `Stock.reserve`, `search.lookup` call it. `removes_cause`.
**Layer.** One owner (`catalog.canonical_sku`), by construction. A type does not apply: SKUs are plain `str`.
**Cousins.** Searched `shop/` for `.upper()`/`.strip()`: `Stock.reserve` (wrong: no strip; fixed with the class, not reported), `search.lookup` (right; now calls the owner). No place outside `shop/`.
**Axes.** Entry point (cart, returns, stock, lookup) x form (canonical, lower case, trailing newline, padded lower case).
**Tests.** tests/test_cart.py, test_returns.py, test_stock.py, test_search.py cases per entry point and form.
**Boundary.** An unknown SKU is still rejected / unmatched (`test_add_unknown_sku`, `test_no_match`); inner characters are not touched.
**Check.** `tests/test_sku_canonical.py` parses each module of `shop/` and fails on a call to upper/lower/strip/lstrip/rstrip/casefold outside catalog.py; control: `name.title()`, `len(sku)` unflagged. Covers C1; runs in the test command.
**Results.** Before: 4 failing subtests (cart, returns, search, stock modules) plus 5 failing behavior tests. After: pass. Cousin stock: fixed with the class.

## F3: not planned
Minor; user limit is majors only.
