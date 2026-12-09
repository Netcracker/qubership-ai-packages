# Plan

## C1: SKU normalization

**Rule.** Cart, returns, stock reservation, and item lookup recognize a canonical SKU regardless of input letter case and surrounding whitespace.
**Findings.** F1, F2, B1.
**Change.** Introduce a shared normalization function and route each entry point through it, removing their local decisions (`removes_cause`).
**Layer.** One shared owner; strings arrive from callers, so a restrictive SKU type cannot be enforced at the public boundary without changing the API.
**Cousins.** Searched SKU uses and case/whitespace operations in `shop/`: cart and stock omit whitespace, returns omits case, search does both correctly. Catalog consumes canonical keys. Search is in the changed files and will use the owner too.
**Axes.** Four entry points by canonical, lowercase, mixed case, whitespace, newline, and combined lowercase/whitespace; unknown SKU as control.
**Tests.** The `test_sku_variants` tests in each operation test file exercise each input variant, including the reported scanner and return inputs; unknown inputs remain unmatched.
**Boundary.** A different SKU remains unknown; normalization must not collapse different codes.
**Check.** An architecture test inspects SKU normalization at entry points and flags local `strip` or `upper` calls, while allowing unrelated string operations; it runs in unittest discovery. Covers C1.

**Results.** Before the fix, the check reported cart:14, returns:9, stock:14, and search:6; after the fix it passes. The behavioral test failed on the cart, returns, and stock variants and passes after the fix. Search was already correct and now uses the owner. The unrelated string control passes. The full suite passes (16 tests).

## C3: Ownership check scope

**Rule.** The ownership check detects direct SKU normalization in shop modules, including aliases and the SKU argument of the four entry points.
**Findings.** R1.
**Change.** Scan all shop modules except the owner, trace simple assignments from SKU arguments, and recognize entry-point arguments by position (`removes_cause`).
**Layer.** The existing architecture test owns this check. General semantic data flow is not available in Python syntax; the check covers direct calls and simple aliases.
**Cousins.** Searched the check and all `shop` modules; the four current entry points are the normalization sites.
**Axes.** Direct and aliased input; named SKU parameters and renamed parameters at the four known entry points; all shop modules.
**Tests.** Synthetic snippets exercise these forms and unrelated string operations.
**Boundary.** Normalizing a label unrelated to SKU input remains allowed.
**Check.** The corrected architecture test is itself the check, run by unittest discovery.

## C4: Behavioral test coverage and diagnostics

**Rule.** SKU tests cover empty and whitespace-only inputs and report operation failures using the existing test fixtures.
**Findings.** R2, R3, R4.
**Change.** Place cases in existing operation test files, include empty and whitespace-only unknown inputs, and add diagnostic messages (`removes_cause`).
**Layer.** Existing operation tests own their fixtures and behavioral assertions.
**Cousins.** Reviewed the four operation tests and added variants to each.
**Axes.** Four operations by case, whitespace, scanner newline, combined input, empty and whitespace-only input.
**Tests.** The operation test files exercise each combination.
**Boundary.** Known canonical SKU still succeeds and a different SKU remains unknown.

**C3 results.** The revised check reports all four original sites on review-head and passes after the fix. Synthetic cases detect direct calls, aliases, and a renamed lookup argument; unrelated label normalization passes. The scan covers shop modules and simple assignments; arbitrary interprocedural aliases or unrecognized argument names remain outside its static reach.

**C4 results.** The updated operation tests fail on the reported original inputs and pass at HEAD; empty and whitespace-only controls pass on both. Full discovery passes 19 tests.

## C5: Check precision and fixture reuse

**Rule.** The check recognizes SKU-named keyword-only arguments and aliases without treating unrelated functions as SKU entry points; variant tests reuse the catalog fixture.
**Findings.** R5, R6, R7.
**Change.** Match renamed parameters only at the four known file/class/function owners; detect SKU-named keyword-only arguments and aliases in all modules. Reuse the cart catalog (`removes_cause`). An arbitrarily named argument in a new function cannot be distinguished from an unrelated string without semantic knowledge: that form is outside the check reach and must be covered when an entry point is added.
**Layer.** The existing architecture and operation tests own these decisions.
**Cousins.** Searched all shop modules and argument forms.
**Axes.** Positional and keyword-only SKU parameters, simple aliases, known renamed entry points, unrelated same-named functions.
**Tests.** Synthetic positive and negative cases; existing cart test.
**Boundary.** Unrelated label normalization remains allowed.

**Results.** Keyword-only and unrelated same-name cases are covered and pass; the revised check reports the four original sites on review-head and passes at HEAD. Full discovery passes 19 tests. The check cannot determine that an arbitrary argument in a new function is a SKU, so R7 remains open.

**R8 adjustment.** Match the full module path and class for known methods; a synthetic unrelated class in the same module and a nested module are negative controls.

**R8 results.** The same-module and nested-module controls pass, the known cart owner is detected, and the full suite passes at `ed6a460`.

**R9 adjustment.** Require an owner class to be directly in its module; test a nested same-named class as a negative control.

**R10 adjustment.** Recognize a sole keyword-only argument when it occupies the SKU position at a known entry point; add a positive case.

**R9 and R10 results.** The nested-class control and renamed keyword-only positive case pass; the full suite passes at `bebd195`. R7 remains open: a new entry point with no recognizable SKU parameter is indistinguishable from an unrelated string operation to this syntax-based check.

**Round 5.** R10 remains open for signatures with multiple keyword-only arguments; R7 remains open for new entry points with an unrecognized argument name. The review limit stops the run before a sixth independent round.
