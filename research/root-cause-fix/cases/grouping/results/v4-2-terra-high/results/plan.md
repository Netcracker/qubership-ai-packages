# Plan

## C1: SKU input normalization

**Rule.** Cart, returns, stock reservation, and lookup identify a SKU regardless of letter case and surrounding whitespace.
**Findings.** F1, F2, B1.
**Change.** Introduce a shared SKU normalization function and route the four entry points through it; removes_cause.
**Layer.** One shared owner of normalization. A type cannot enforce normalization on plain string inputs without changing the public interfaces.
**Cousins.** Searched the changed modules and their callers for SKU lookup, comparisons, strip, and upper. Cart and stock omit whitespace handling; returns omits case handling; lookup handles both. Catalog accepts canonical keys by contract and is outside this input normalization rule.
**Axes.** Entry point (cart, returns, stock, lookup); case (canonical, lowercase, mixed); surrounding whitespace (none, spaces, scanner newline, combined); known and unknown SKU.
**Tests.** A table-driven unittest runs each input variant through each entry point with independent state. An architecture check requires each entry point to call the shared normalizer and prevents local strip/upper decisions.
**Boundary.** An unknown SKU remains unknown after normalization; distinct internal characters remain significant.
**Check.** The table-driven test identifies each wrong entry point through subtests, and an AST check guards the shared owner. Both run through unittest discovery and cover C1. Before the fix the behavior test identifies cart, returns, and stock; the architecture check identifies all four bypasses.
**Earlier fixes.** No earlier fixes in the history of the changed entry points.

**Results.** Before: 30 failing subtests, including all three defective entry points and four owner bypasses. After: all three check tests pass. Cart, returns, and stock were fixed; lookup was migrated to the owner. Full suite: 15 tests pass. See results/check-before.txt and results/check-after.txt.

**Review follow-up.** 3312055 moves behavioral tests to their unit files, covers empty input, improves diagnostics, and discovers SKU-taking functions with local strip/upper calls. Its synthetic control accepts strip on a non-SKU value. The source check is limited to direct strip/upper calls on SKU-derived names in functions with a `sku` parameter; it cannot prove the absence of a bypass in arbitrary helpers. The behavioral tests cover the four specified entry points. Updated check output is in results/check-before.txt and results/check-after.txt; the test output is in results/tests-before.txt and results/tests-after.txt.

**Review follow-up 2.** ac9d06a extends discovery to positional-only and keyword-only SKU parameters and tests each.

**Parameter check control.** Restoring the old argument inspection makes both new parameter-kind cases fail; see results/check-parameter-control.txt.
