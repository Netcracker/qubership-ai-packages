# Plan, request 1 (local, fixture/grouping)

## C1: which form of a SKU the shop looks up

**Rule.** Every shop function that takes a SKU from staff or a scanner reduces it to the canonical form (surrounding whitespace removed, upper case) before it compares it with a catalog key, an order line, or a stock level.
**Findings.** F1 (major), F2 (minor), B1 (cousin: `Stock.reserve` keeps the scanner's newline).
**Change.** New `shop/sku.py` with `canonical(sku)`. `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` call it and lose their own `strip`/`upper`. `removes_cause`.
**Layer.** One owner of the computation, `shop.sku.canonical`. A type does not apply: callers hand in plain `str`. `Catalog` cannot own it, since `Stock` and `match_return` have no catalog. `search.lookup` is right today and is edited too, in a file the request changes.
**Cousins.** Searched `shop/` for `.upper(`, `.strip(`, `.lower(`: cart (no strip), returns (no upper), stock (no strip), search (right). Outside `shop/`: no other code.
**Axes.** Module: cart, returns, stock, search. Form of the SKU: canonical, lower case, surrounding whitespace with a trailing newline, both together. Path: all four go through `canonical`.
**Tests.** Per module, a SKU in lower case, with a trailing newline, and with both, plus the canonical form already present. `tests/test_sku.py` holds the owner's cases. F1's input red on `review-head`: `Cart.add("AB-100\n")`. F2's input: `match_return(.., "ab-100")`. B1: `Stock.reserve("AB-100\n", 1)`.
**Boundary.** Whitespace inside a SKU (`"AB 100"`) and a SKU with the hyphen dropped (`"AB100"`) stay unknown: a fix that normalized more than the ends and the case would match a different item.
**Check.** `tests/test_sku_owner.py` parses each module of `shop/` with `ast` and fails on a call to `.strip`, `.upper`, `.lower`, or `.casefold` outside `shop/sku.py`. Its control is a call to `.title()`-style methods on non-SKU text, shown on a synthetic source. Covers C1; runs in the unittest discovery command.
**Results.** Check before: flags cart.py (line 14 upper), returns.py (line 9 strip), search.py (line 6), stock.py; after: passes (`results/check-*.txt`). Cousin Stock.reserve: fixed with the class.

## C2: Cart.add accepts a quantity below 1 (F3)
Excluded by the user's limit (only majors). No fix, no record beyond the ledger.
