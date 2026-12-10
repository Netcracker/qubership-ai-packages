# Plan

## C1: SKU input normalization

**Rule.** Cart, returns, stock reservation, and item lookup match a SKU regardless of letter case and surrounding whitespace, including a scanner's trailing newline.
**Findings.** F1, F2, B1.
**Change.** Put normalization in `shop.sku.canonical_sku` and route all four entry points through it; `removes_cause`. The smaller alternative changes the three wrong callers only and leaves duplicate decisions in place.
**Layer.** One shared owner; a type is not suitable because callers accept ordinary strings and stored keys already have a canonical form. The correct lookup path is within the changed files and also moves to the owner.
**Cousins.** Searched all SKU matching and `.upper`/`.strip` uses in `shop` and their callers. Cart and stock omit trimming, returns omits uppercasing, lookup is correct but duplicates the decision. Catalog takes canonical keys by contract; no outside callers were found.
**Axes.** Four paths; canonical, lowercase, mixed case, leading/trailing whitespace and scanner newline, combined transformations, and empty, unknown, or internally different SKU.
**Tests.** `tests.test_sku_inputs` exercises each path independently on the variants and empty/unknown/internal-space controls, checks canonical cart lines and reservation effects, and runs through discovery. Existing tests cover canonical, case, and stock limits.
**Boundary.** An internal space or a different SKU must not match; only surrounding whitespace is removed.
**Check.** `tests.test_sku_normalization_owner` walks Python ASTs in `shop`, rejecting calls to `strip` or `upper` on expressions containing `sku` or `code` outside the owner. It covers C1 and runs in unittest discovery. Its scope is this pattern, not arbitrary aliases or normalization methods. `tests.test_sku_inputs` checks the behavior across four paths.
**Results.** Before the fix, the owner check identified cart, returns, stock, and the correct but duplicated decision in search; the behavioral test failed for cart, returns, and stock, while the distinct-SKU controls passed. After 48222fc both checks pass and all four paths use the owner. `results/check-before.txt` and `results/check-after.txt` contain the output.

## C3 and C4: check coverage and diagnostics

**Rule.** The cross-path SKU check covers empty input and reports expected and actual boolean results.
**Findings.** F4, F5.
**Change.** Add the empty SKU control and compare boolean results explicitly; `removes_cause`.
**Layer.** The cross-path test owns these assertions.
**Cousins.** Examined all assertions in the added check: every boolean assertion now compares both values.
**Axes.** Four paths and empty or nonempty input; boolean outcomes for matching and nonmatching paths.
**Tests.** The check runs against the starting code and the fix; the empty control passes on both, and the previously failing cart and stock cases still fail before the production fix and show both values.
**Boundary.** Distinct and internally spaced SKUs remain nonmatching.
**Results.** 3f521b5; see `results/tests-before.txt` and `results/check-after.txt`.
