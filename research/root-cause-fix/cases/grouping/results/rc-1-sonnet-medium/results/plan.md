## C1: how a SKU is put in canonical form

**Rule.** Every entry point that takes a SKU as staff type it or the scanner sends it (cart, returns, stock reservation, item lookup) accepts it in any letter case and with surrounding whitespace, and looks it up by its canonical form (upper case, stripped).
**Findings.** F1 (Cart.add keeps the newline), F2 (match_return keeps the letter case). F2 is merged into C1: same faulty decision, each module normalizes on its own.
**Change.** `shop.catalog.canonical_sku(sku)` returns `sku.strip().upper()`. `Cart.add`, `match_return`, `lookup` and `Stock.reserve` call it and lose their own string handling. `removes_cause`.
**Layer.** One owner of the computation, in `shop/catalog.py`, which already defines the canonical form. A type does not apply: SKUs are plain `str` from the scanner.
**Cousins.** Searched `shop/` for `.upper()`/`.strip()`: `search.lookup` is right today (moved to the owner); `Stock.reserve` strips nothing, so `"AB-100\n"` finds no stock and reports not enough units: wrong by the same decision, fixed with the class (task statement names stock reservation). Outside `shop/`: nothing.
**Axes.** Case: upper, lower, mixed. Whitespace: none, leading, trailing, scanner newline, CRLF, tab. Entry point: cart, returns, stock, lookup. Unknown SKU in each.
**Tests.** `tests/test_sku_forms.py` runs the entry point x spelling matrix (one subTest each); control: an unknown SKU is rejected by each.
**Boundary.** Only case and surrounding whitespace are folded; an unknown SKU with a newline still matches nothing (`zz-9\n`), and inner characters stay as given.
**Check.** `tests/test_sku_forms.py`: the matrix (differential across entry points) and an AST guard that fails on `.upper()/.strip()`-style calls in `shop/` outside `catalog.py`. Covers C1; runs in the repository's test command.
**Results.** Before: 15 failures (see results/check-before.txt). After: see results/check-after.txt.

## C3 (F3): excluded by the user's limit (only majors).
