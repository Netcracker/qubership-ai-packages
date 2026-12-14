# Plan

Limit: only majors. No questions open. No workers (one behavior class).

## C1: the canonical form of a SKU (F1, F2 merged)
**Rule.** Every operation that takes a SKU as staff type it or the scanner sends it (cart add, return matching,
stock reservation, item lookup) reduces it to the canonical form (no surrounding whitespace, upper case) through one function.
**Findings.** F1 (major), F2 (minor, same cause: returns strips but does not upper-case).
**Change.** New `shop/sku.py: canonical(sku)`; `Cart.add`, `match_return`, `Stock.reserve`, `lookup` call it and lose their own
`.strip()`/`.upper()`. `removes_cause`.
**Layer.** One owner (2). A type (1) would change the public str signatures.
**Cousins.** Searched shop/: stock.reserve has the same defect as F1 (upper, no strip) - fixed with the class. search.lookup is right today; moved to the owner.
**Axes.** Site (cart, returns, stock, lookup) x input (canonical, lower, trailing newline, padded lower-case).
**Tests.** `tests/test_sku.py`: table over site x input; unit tests of `canonical`.
**Boundary.** An unknown SKU still misses; inner whitespace ("AB 100") is not removed (wider fix would match a different SKU).
**Check.** `tests/test_sku.py` AST test: fails on any `.strip()`/`.upper()` call in shop/ outside shop/sku.py. Control: `.lower()`-free modules / other methods unflagged. Runs in the unittest suite.
**Replaces.** No earlier fix cases in a triggered family; the per-site strip/upper calls are removed.

## C3: quantity below 1 (F3, minor) - excluded by "only majors".
