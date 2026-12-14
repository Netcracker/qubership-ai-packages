# Plan (limit: only majors)

## C1: SKU canonicalization
**Rule.** Every entry point that takes a SKU turns it into its canonical form (stripped, upper case) the same way, whatever the entry point.
**Findings.** F1 (major), F2 (minor, same cause: the class has a major member, so it is fixed whole).
**Change.** New `shop/sku.py` with `canonical_sku`; `Cart.add`, `match_return`, `Stock.reserve`, `lookup` call it and lose their own `.strip()`/`.upper()`. `removes_cause`.
**Layer.** One owner, `canonical_sku`. A type does not apply: SKUs are plain `str` and nothing type-checks.
**Cousins.** Searched `shop/`: `Stock.reserve` (not reported) upper-cases only, so "AB-100\n" is not reserved; `lookup` is correct today but computes it itself, so it moves to the owner. Cart and returns are the reported sites.
**Axes.** Entry point (cart, returns, stock, search) by input (canonical, lower case, trailing newline, surrounding spaces, mixed case + whitespace).
**Boundary.** An unknown SKU still misses; inner whitespace ("AB 100") is not removed.
**Check.** `tests/test_sku_owner.py`: AST guard that fails on any `.strip()`/`.upper()` call in `shop/` outside `shop/sku.py`. Control: the guard's own sample with a non-SKU use of another method is not flagged. Covers C1. Runs in the unittest suite.
**Tests.** `tests/test_sku_entry_points.py`: one case per entry point and input.

## C3 (F3, minor): quantity below 1 — excluded by the limit ("Only majors").

## Results
C1: check and tests fail on review-head (10 failures: stock misses newline/tab, cart misses newline/whitespace, returns misses lower case, owner guard flags 4 files); all 18+ pass after the fix. Cousin Stock.reserve (no strip) fixed with the class; lookup moved to the owner.
