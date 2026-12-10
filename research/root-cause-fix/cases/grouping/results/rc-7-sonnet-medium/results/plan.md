# Plan (request 1, start 4ba076a)

## C1: which spelling of a SKU the shop accepts

**Rule.** Cart, returns, stock reservation and item lookup treat a SKU typed in any letter case, with any surrounding whitespace (including the scanner's newline), as the canonical SKU (upper case, stripped).
**Findings.** F1 (cart, newline), F2 (returns, lower case); cousin B1 (stock.reserve ignores surrounding whitespace). Merged: C1 and C2 of the review share one cause, canonicalisation decided separately in each module.
**Change.** `shop.catalog.canonical_sku(sku)` is the one owner (`sku.strip().upper()`); `Cart.add`, `match_return`, `lookup`, `Stock.reserve` call it and drop their own strip/upper. `removes_cause`.
**Layer.** One owner of the computation that every entry goes through. A type does not apply: SKUs arrive as plain `str` from callers outside the reach.
**Cousins.** Searched shop/ for `.upper(`/`.strip(`: cart (no strip, F1), returns (no upper, F2), search (right), stock (no strip, B1; reported by neither finding). Catalog.get takes canonical SKUs only, unchanged.
**Axes.** Entry point (cart, returns, search, stock) x case (upper, lower, mixed) x whitespace (none, trailing newline, leading and trailing spaces). Unknown SKU as negative control.
**Tests.** tests/test_sku_entry_points.py runs every combination through all four entry points (red on review-head for cart newline, returns lower case, stock whitespace); unknown SKU returns False/None on each (control). Existing per-module tests stay.
**Boundary.** Inner whitespace and other characters are kept: "AB 100" does not match "AB-100"; a fix that removed all whitespace would accept it.
**Check.** The same test file: the matrix above, plus a source guard that fails on `.strip()`/`.upper()` of a variable named sku/code in shop/ outside catalog.py (control: `label.upper()` unflagged). Covers C1. Runs in the unittest command.
**Results.** (below)

## C3 (review): Cart.add quantity below 1 — F3, minor
Excluded by the user's limit (only majors); no member of its class is major.

**Results (C1).** check-before: 22 failures on review-head code (Cart.add, match_return, Stock.reserve spellings; guard flags cart, returns, search, stock); check-after: OK. B1 (Stock.reserve whitespace) fixed with the class.
