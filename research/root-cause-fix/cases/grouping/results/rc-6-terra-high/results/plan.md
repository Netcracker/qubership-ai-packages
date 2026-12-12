# Plan

## C1: SKU normalization

**Rule.** Cart, returns, stock reservation, and item lookup accept a SKU in any letter case with surrounding whitespace and compare it to its canonical form.
**Findings.** F1, F2, B1.
**Change.** Add a single SKU normalization function and use it at each of the four entry points; remove their separate decisions. Shape: `removes_cause`. The smaller alternative repairs the three wrong computations while leaving four owners.
**Layer.** A shared function owns the computation. A type cannot enforce this at the public boundaries without changing the string API.
**Cousins.** Searched `shop` and `tests` for SKU references and `strip` and `upper`; cart, returns, stock, and lookup compute this property. Lookup is correct today. Catalog accepts canonical SKUs by contract; its callers are in reach.
**Axes.** Entry point: cart, returns, stock, lookup; case: canonical, lower, mixed; whitespace: none, leading, trailing including scanner newline, both; unknown SKU. These dimensions are exercised at each entry point.
**Tests.** `tests.test_sku_inputs` exercises each path with canonical and transformed known SKUs and unknown controls. `tests.test_sku_ownership` flags `strip` or `upper` directly on a variable named `sku` outside the owner.
**Boundary.** An unknown SKU remains unknown; internal whitespace remains significant.
**Check.** `python3 -m unittest tests.test_sku_ownership` inspects shop Python ASTs recursively for strip/upper calls directly on `sku` outside the owner, with a non-SKU `upper` control. It covers C1 and runs in discovery.
**Results.** Before: the check flags cart, returns, stock, and lookup; the behavior test fails for cart, returns, and stock. After `2ccb6df`: the check and full suite pass. Cart, returns, and stock are fixed; lookup uses the shared owner and retains its behavior. The check detects direct calls on `sku`, not aliases or other normalization methods.

## C3–C5: Review of tests and check

**Rule.** Tests cover the input boundary, report the operation and operands, and inspect every production Python file in the check's scope.
**Findings.** F4, F5, F6.
**Change.** Add empty and whitespace-only controls, compare recursive glob results with an independent walk, and label Boolean results. Shape: `removes_cause`.
**Layer.** The behavior test and ownership check own their respective input selection, file selection, and diagnostics.
**Cousins.** Inspected both new test modules; the ownership check is the only production-file selection; Boolean method results occur in the input test.
**Axes.** Empty and whitespace-only unknown inputs at all four entry points; nested and top-level Python files; known and unknown SKU operations.
**Tests.** `tests.test_sku_inputs` and `tests.test_sku_ownership` run on the starting revision and final revision. The empty cases pass before and after; the original defects and all four ownership sites still fail before and pass after.
**Boundary.** Existing known and unknown inputs remain covered; unrelated string conversions remain allowed.
**Results.** `results/tests-before.txt`, `results/check-before.txt`, `results/tests-after.txt`, and `results/check-after.txt` record the runs. F4–F6 were written after final-review and fixed in `a271496` and `006e8b3`.
