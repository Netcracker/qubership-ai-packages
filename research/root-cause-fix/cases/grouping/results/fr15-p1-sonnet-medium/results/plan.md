# Plan (request 1, local://fixture/grouping/1)

## C1: SKU canonical form is computed ad hoc at each entry point

**Rule.** Every function that takes a SKU as staff type it or the scanner sends it treats all spellings of one SKU
(any letter case, any surrounding whitespace) as the canonical SKU, and other SKUs stay distinct.
**Findings.** F1 (Cart.add, newline), F2 (match_return, lower case); cousin B1 (Stock.reserve keeps whitespace).
**Change.** New `shop/sku.py` with `canonical_sku(raw)` = `raw.strip().upper()`; `Cart.add`, `match_return`, `lookup`
and `Stock.reserve` call it and compute no form of their own. `removes_cause`.
**Layer.** One owner of the computation (section 6, item 2). A type does not apply: SKUs arrive as `str` from outside.
**Cousins.** Searched `shop/` for `.upper(`/`.strip(`: cart, returns, search, stock. `search.lookup` is right today;
B1 stock is wrong (no strip). Outside shop/: none (tests only).
**Axes.** Entry point (cart, returns, search, stock) x spelling (case, leading/trailing whitespace, newline, CRLF) x
known/unknown SKU.
**Tests.** `tests/test_sku_forms.py`: all four entry points x all spellings, red on `review-head` for cart (newline),
returns (case), stock (whitespace). Existing per-module tests stay.
**Boundary.** Different SKUs stay different (`ZZ-1`, `ab-101\n`): a fix that dropped all non-alphanumerics or matched
by prefix would find them. Inner whitespace is not touched.
**Check.** The same test is the check: a metamorphic test over every entry point (list `ENTRY_POINTS`); runs in the
repository's test command. Covers C1. Control: UNKNOWN SKUs. A new entry point must be added to the list.
**Results.** See results/check-before.txt and check-after.txt.

## Not fixed (limit: only majors)
F3 (C3, minor): quantity below 1. No member inside the limit; class excluded. `Cart.add` still has this wrong result.
