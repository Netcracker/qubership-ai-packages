## C1: how an entry point reads a SKU

**Rule.** Every entry point that takes a SKU from staff or the scanner (cart, return matching, stock reservation, item lookup) reads it as its canonical form: surrounding whitespace removed, upper case.
**Findings.** F1, F2, B1.
**Change.** New `shop/sku.py` with `canonical_sku(sku)` (`strip().upper()`); `Cart.add`, `match_return`, `Stock.reserve`, `search.lookup` call it and lose their own strip/upper. `removes_cause`.
**Layer.** One owner (`canonical_sku`) that all four go through. A type does not apply: SKUs are plain `str` passed by callers. A new module rather than `catalog.py`, which the request does not change.
**Cousins.** Searched `shop/` for `.strip(`/`.upper(`: `cart.py` (upper only, F1), `returns.py` (strip only, F2), `stock.py` (upper only, B1, not reported), `search.py` (both, right). `Catalog.get` takes canonical SKUs by contract. Nothing outside `shop/` and `tests/`.
**Axes.** Entry point (cart, returns, stock, search) x form of input (canonical, lower case, trailing newline, surrounding whitespace plus lower case, unknown/inner-space SKU).
**Tests.** `tests/test_sku.py`: all forms on all four entry points (subTest per case). Existing tests stay.
**Boundary.** `"AB 100"` (inner space) must not match `AB-100`: a fix that removed all whitespace or stripped non-alphanumerics would be too wide.
**Check.** `tests/test_sku_owner.py` parses `shop/*.py` with `ast` and fails on any `.strip()` or `.upper()` call outside `shop/sku.py`, one diagnostic per call. Control: a `.lower()`-free file set has none; the check's own self-test feeds a source with a call and expects one diagnostic. Covers C1; runs in the test command.
**Results.** Check before the fix: 5 diagnostics (cart.py:14, returns.py:9, search.py:6 x2, stock.py:14) and 11 failing subtests (cart_add x3, return_match x4, stock_reserve x3); after: 16 tests OK. Cousins: Stock.reserve fixed with the class (B1); search.lookup was already right and now uses the owner.
