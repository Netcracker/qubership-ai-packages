# Plan for fixture/grouping #1

The user selected majors, authorized a lint rule or tests and changes to how tests run, and authorized proceeding on the plan. Nothing is deferred. This request is local and has no review threads.

The baseline suite passed all 12 tests with `python3 -m unittest discover -s tests -t .` at `review-head`.

## C1. Canonical SKU input

**Rule.** Cart add, return matching, stock reservation, and item lookup resolve a staff-entered or scanned SKU against the canonical key obtained by trimming surrounding whitespace and uppercasing the remaining text.

**Findings.** F1, F2, and B1. The source's C1 and C2 both arise because the entry points each decide how to canonicalize the same input. F1 makes the class eligible under the majors-only limit.

**Change.** Add `shop.sku.canonicalize_sku` using the trim-and-uppercase computation from item lookup. Route `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` through it and remove their inline conversions. Shape `removes_cause`.

**Layer.** One function owns conversion of raw SKU input. The public entry points take strings and the stored keys are canonical strings, so requiring a new SKU type would change those contracts. The catalog serves exact canonical-key lookup and return matching also works without a catalog.

**Cousins.** Searched `shop/`, `tests/`, and the README for SKU parameters, conversions, and callers. `Stock.reserve` misses surrounding whitespace (B1), and `lookup` computes the right result inline. The four entry points are in the reviewed change. `Catalog.get` predates the change and expects a canonical key. Order lines and stock levels are also supplied with canonical keys. No other callers or conversions surfaced. The history has the base catalog and the reviewed feature, with no earlier corrective commits.

**Axes.** Four entry points by uppercase, lowercase, and mixed case by unpadded, leading space, trailing space, scanner newline, and whitespace at both ends. Check exact matching for an unknown SKU, a SKU with internal whitespace, empty input, and whitespace-only input.

**Tests.** Use content-named `unittest` subtests over the shared valid input table in the existing cart, returns, stock, and lookup test classes. Check the cart's canonical key and the stock balance under the canonical key. Run separate sets of unmatched-SKU subtests. Keep the existing quantities and return values represented.

**Boundary.** `"A B-100"` must not match `"AB-100"`. The unmatched-SKU tests also keep empty and whitespace-only input distinct from known SKUs queried against the fixture.

**Check.** Add an AST-based test discovered by the existing unittest command. It flags direct trimming and case conversion on variables named `sku` or ending in `_sku` in `shop/` outside `canonicalize_sku`. Run it before the production edit and require one diagnostic per inline conversion, including the currently correct lookup. Its control uses the same string methods on a label.

**Results.** The changed tests against `review-head` report 12 failing cart subtests, 10 failing returns subtests, and 12 failing stock subtests. Lookup and every unmatched-SKU test pass. The ownership check flags `Cart.add`, `match_return`, `lookup`, and `Stock.reserve` before the fix. On `33eaeb5` both ownership tests and the full 14-test suite pass. B1 is fixed with C1. Lookup now uses the shared owner and its results pass before and after the edit. The logs are `results/tests-before.txt`, `results/check-before.txt`, `results/check-after.txt`, and `results/tests-after.txt`.

## C3. Cart quantity

F3 is a separate decision about the accepted quantity. Its only finding is minor, so the user’s majors-only limit excludes it.

## C4. Ownership test name

**Rule.** The ownership test name states that the scan checks direct normalization calls on SKU-named variables.

**Findings.** F4. The fix introduced this naming issue, so the review's severity limit does not exclude it.

**Places.** The tracked-file search found the old name in its declaration in `tests/test_sku_ownership.py`. Rename it to `test_direct_normalization_of_sku_named_variables_is_centralized`. This is a wording-only class.

**Verification.** Commit `c6b03b5` names the receiver scope. The current tests against an export of `review-head` reproduce the same 34 behavior failures and four ownership diagnostics. Both ownership tests and all 14 tests pass at `c6b03b5`. The before and after logs use the new test name.
