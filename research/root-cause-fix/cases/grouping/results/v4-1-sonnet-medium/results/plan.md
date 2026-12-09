## C1: how a SKU is brought to its canonical form
**Rule.** Every function that takes a SKU from a person or a scanner brings it to canonical form (stripped, upper case) with one function, `canonical_sku`, before it compares or looks it up.
**Findings.** F1, F2, B1 (cart, returns, stock and search each decided it; search was right).
**Change.** `shop.catalog.canonical_sku(sku)` returns `sku.strip().upper()`; `Cart.add`, `match_return`, `Stock.reserve`, `lookup` call it and lose their own strip/upper. `removes_cause`.
**Layer.** One owner of the computation, next to the Catalog that defines the canonical form. A type does not apply: SKUs are plain `str` across public signatures.
**Cousins.** Searched shop/ for `.strip`/`.upper`/`.lower`: cart, returns, stock, search. `Catalog.get` takes canonical SKUs by contract and is left. Nothing outside shop/.
**Axes.** Function (add, match_return, reserve, lookup) by form (canonical, lower case, trailing newline, surrounding spaces, lower case with newline).
**Tests.** Table-driven subtests per function and form in each test file; unknown SKU controls.
**Boundary.** An unknown SKU or a SKU with inner whitespace ("AB 100") must still not match; a fix that removed all whitespace would match it.
**Check.** `tests/test_canonical_sku.py` walks shop/*.py with `ast` and fails on any `.strip`/`.upper`/`.lower` call outside `canonical_sku`; control: other attribute calls (`.get`, `.join`) are not flagged. Covers C1. Runs in the unittest command.
**Replaces.** None (not recurring; earlier commit's search path was right).

## C3: quantity below 1 (excluded by the limit; no member rated major)
