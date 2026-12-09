Limit: "only majors". Nothing deferred. No questions open.

## C1: canonical form of a SKU at every entry point (F1, F2, cousin B1)
**Rule.** Every entry point that takes a SKU (cart, returns, stock reservation, item lookup) reduces it to the canonical form (stripped, upper case) through one function before comparing it to a stored SKU.
**Findings.** F1 (major), F2 (minor, same cause, fixed with the class), B1 (cousin: Stock.reserve does not strip).
**Change.** `canonical_sku` in shop/catalog.py, next to the definition of the canonical form; Cart.add, match_return, lookup and Stock.reserve call it. `removes_cause`.
**Layer.** One owner (catalog.py defines the form). A type does not apply: SKUs are plain str.
**Cousins.** Searched shop/: cart, returns, search, stock each had a private strip/upper; stock lacks strip.
**Axes.** entry point x case (canonical, lower, mixed) x whitespace (none, trailing newline, leading/trailing spaces, tab).
**Tests.** tests/test_sku_forms.py, one subtest per entry point and form.
**Boundary.** An unknown SKU, and a SKU with inner whitespace ("AB 100"), still match nothing: only surrounding whitespace is removed.
**Check.** The same table test (entry points x forms) plus an AST guard that fails on `.upper()`/`.strip()` calls in shop/ outside catalog.py. Covers C1. Runs in the unittest suite.
**Replaces.** Cart's `sku.upper()`, returns' `sku.strip()`, search's `strip().upper()`, stock's `sku.upper()`: each removed, now the owner call.

## C3: excluded by the limit (F3, minor): Cart.add accepts quantity < 1.
