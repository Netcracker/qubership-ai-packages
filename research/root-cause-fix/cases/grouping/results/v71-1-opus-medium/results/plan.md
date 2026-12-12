# Plan: fixture/grouping#1

## C1: the canonical form of a SKU that staff type or the scanner sends

**Rule.** Every entry point that takes a SKU from staff or the scanner (cart, returns, stock reservation, item lookup)
turns it into the canonical form, upper case with surrounding whitespace removed, before it compares it with a stored
SKU; so a SKU in any letter case and with any surrounding whitespace gives the same result as its canonical form.
**Findings.** F1, F2, B1.
**Change.** A new owner, `shop.sku.canonical_sku(sku)`, returns `sku.strip().upper()`. `Cart.add`, `match_return`,
`Stock.reserve` and `lookup` call it and lose their own `strip`/`upper` calls. `removes_cause`. `lookup` is right today,
but it is in a file the request changes, so it moves to the owner too (fix by construction, step 3 of address-review).
**Layer.** One owner of the computation, `canonical_sku`. A type does not apply: the entry points are public functions
whose callers pass a plain `str`, and a SKU type would change their signatures for every caller.
**Cousins.** Searched `shop/` for `strip`, `upper`, `lower`, `casefold` and for every function with a `sku` parameter:
`Cart.add` (wrong: no strip, F1), `match_return` (wrong: no upper, F2), `Stock.reserve` (wrong: no strip, B1, not
reported), `lookup` (right). `Catalog.get` takes a canonical SKU by its documentation and is not an entry point. Nothing
outside `shop/` and `tests/`.
**Axes.** Entry point (cart, returns, stock, lookup) by input form (canonical, lower case, mixed case, trailing newline,
surrounding spaces and tabs, lower case with trailing newline).
**Tests.** In each entry point's own test file (`tests/test_cart.py`, `test_returns.py`, `test_stock.py`,
`test_search.py`): `test_*_accepts_a_sku_in_any_case_with_surrounding_whitespace`, one subtest per input form, and
`test_*_keeps_whitespace_inside_a_sku`. `tests/test_sku.py` tests the owner directly, including a scanned empty line.
**Boundary.** Whitespace inside a SKU is kept: `"AB -100"` is not `"AB-100"`, so a wider fix that removed all whitespace
would match the wrong item. A control case per entry point asserts it stays unmatched.
**Check.** `tests/test_sku_owner.py`: an AST walk of `shop/` that fails on a call to `strip`, `lstrip`, `rstrip`,
`upper`, `lower` or `casefold` on a name containing `sku` outside `shop/sku.py`, with one diagnostic per place. Control:
the same methods on a name that is not a SKU are not flagged (a unit test of the checker on a snippet). It matches
direct method calls on a SKU-named variable; it does not see a SKU stored under another name. Covers C1; runs in
`python3 -m unittest discover -s tests -t .`.
**Results.** The check on `954889c` flags five calls in four places: `shop/cart.py:14` `sku.upper()`,
`shop/returns.py:9` `sku.strip()`, `shop/search.py:6` `sku.upper()` and `sku.strip()`, `shop/stock.py:14`
`sku.upper()` (`results/check-before.txt` at the repository root, not committed); on `e5aa3fe` it passes
(`results/check-after.txt`). The entry-point tests fail
at start on 9 subtests (cart and stock: newline, spaces and tab, CRLF; returns: lower, mixed, CRLF) and pass after.
Cousins: `Stock.reserve` (B1) fixed with the class; `lookup` moved to the owner. The whitespace-inside controls pass
before and after.
