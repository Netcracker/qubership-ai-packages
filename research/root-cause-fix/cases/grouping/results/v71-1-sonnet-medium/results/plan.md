Start: 4b6e09e (review-head), 2026-12-09. Limit: only majors.

## C1: how a SKU is canonicalized (merges review C1 and C2)
**Rule.** Every entry point that takes a SKU from a person or a scanner turns it into the canonical form (stripped, upper case) with one function before it compares or looks it up.
**Findings.** F1 (major), F2 (minor, same decision, so fixed with the class), B1 (cousin).
**Change.** `shop.catalog.canonical_sku(sku)` returns `sku.strip().upper()`; `Cart.add`, `match_return`, `lookup`, `Stock.reserve` call it and carry no strip/upper of their own. `removes_cause`.
**Layer.** One owner (layer 2). A type does not apply: SKUs are plain `str` and `Catalog.get` is a public contract for canonical SKUs.
**Cousins.** Searched shop/ for `.upper(`/`.strip(`: cart (upper only), returns (strip only), search (both), stock (upper only; B1: `reserve("AB-100\n")` fails to find the level).
**Axes.** entry point (cart, returns, search, stock) x variant (canonical, lower case, trailing newline, surrounding spaces, lower case with newline).
**Tests.** tests/test_sku_forms.py: one subTest per entry point and variant.
**Boundary.** An unknown SKU, and an interior space ("AB 100"), still match nothing: stripping is not whitespace removal.
**Check.** tests/test_sku_canonical.py walks shop/*.py with `ast` and fails on a `.strip`/`.upper` call outside `canonical_sku`. Control: `.upper()` not used on a SKU does not exist in shop/, so the control is `canonical_sku` itself being allowed. Covers C1; runs in the unittest command.
**Results.** see results/check-before.txt, check-after.txt.

## C3 (F3, minor): excluded by the limit, a different cause (quantity validation).
