# Plan

Limit: "only majors". Classes after grouping: F1 (major) and F2 (minor) share one cause, so C1 and C2 merge into C1 and are fixed whole. C3 (F3, minor) is excluded.

## C1: how a SKU is canonicalized
**Rule.** Every place that takes a SKU as staff type it or the scanner sends it reduces it to the canonical form (stripped, upper case) through one function before comparing or looking it up.
**Findings.** F1, F2 (merged from C2). Cousins: B1 stock.reserve (no strip), B2 search.lookup (right today, computes it itself).
**Change.** New `shop/sku.py: canonical_sku`; `Cart.add`, `Stock.reserve`, `match_return`, `lookup` call it. `removes_cause`.
**Layer.** One owner function that every place goes through. A type does not apply: SKUs arrive as plain `str`.
**Cousins.** Searched `shop/` for `.strip()`/`.upper()`: cart, returns, stock, search. Catalog.get takes canonical SKUs by contract and is untouched.
**Axes.** Entry point (cart, return, reserve, lookup) by input form (canonical, lower case, mixed case, trailing newline, surrounding spaces, unknown SKU).
**Tests.** `tests/test_sku.py` for the owner, one table case per form; each entry point gets a test for the forms it got wrong.
**Boundary.** Interior whitespace is not removed (`"AB 100"` stays unknown): a wider fix would match a SKU nobody sent.
**Check.** `tests/test_sku_owner.py`: AST walk over `shop/` that flags `.strip/.upper/.lower/.casefold` on a SKU-named value outside `shop/sku.py`. Control: `name.upper()`. Runs in the unittest suite. Covers C1.
**Replaces.** Nothing earlier in a recurring family; the per-site strip/upper calls are removed.

## C3 (F3): excluded by the user's limit ("Only majors").
