# Review fix plan for fixture/grouping #1

Start at `e6a22a0dc7ba80fd52b0ff05ea18c068accb8b32` (`review-head`). On December 10, 2026, `python3 -m unittest discover -s tests -t .` passed all 12 existing tests. No build command is specified in the repository.

The majors-only limit selects C1 as a whole. It initially excluded C2, the separate minor about cart quantities (F3). Independent review round 1 found that C1 caused the invalid-quantity result to regress for scanned SKUs (F5), so C2 also needs a fix. F4 remains open pending the intended Unicode case rule. The current conversion follows the original lookup's Python uppercase behavior and maps `ß-100` to `SS-100`. The task leaves the intended resolution with distinct `SS-100` and `ẞ-100` keys unsettled.

## C1. Canonicalize typed and scanned SKUs

**Rule.** Cart additions, returns, stock reservations, and item lookups resolve an input SKU using its uppercase form with surrounding whitespace removed and internal characters preserved except for case.

**Findings.** F1 (cart whitespace), F2 (returns case), and B1 (stock whitespace). F1 and F2 are in separate source classes but share the decision each workflow made about interpreting a raw SKU.

**Change.** Add `shop.sku.canonicalize_sku` and call it from `Cart.add`, `match_return`, `Stock.reserve`, and `lookup`. Keep the stored canonical keys and each workflow's existing result and mutation semantics. Shape `removes_cause`.

**Layer.** `shop.sku.canonicalize_sku` owns the conversion from a raw SKU string to the canonical key. A required canonical type or a caller contract requiring canonical inputs would force staff and scanner callers to convert their inputs and would change the existing interfaces. Item lookup already implements the rule and is within the reviewed files. The smaller alternative is to complete the conversion separately in cart, returns, and stock while leaving lookup as it is. That leaves four owners of the rule, so use the shared conversion.

**Cousins.** Searched `shop/`, `tests/`, and `README.md` for SKU references, case and whitespace operations, and callers of the four workflows and `Catalog.get`. Stock repeats the cart's incomplete conversion (B1). Lookup applies both operations and will use the owner. Outside the changed files, `shop/catalog.py` consumes canonical keys and does no raw-input conversion. Its existing callers and storage contract can keep passing those keys. `git log -p -G 'sku\.(strip|upper)' -- shop` shows the four conversions were introduced by the request with no earlier fixes for the same decision.

**Axes.** The path is cart, returns, stock, or item lookup. Input spelling includes canonical case, case variation alone, the scanner's trailing newline alone, and mixed case with whitespace at both ends. The resulting key may exist, be absent with internal whitespace, or be empty after trimming. On cart additions and stock reservations the normalized key determines which existing entry receives the update.

**Tests.** Run `tests.test_cart`, `tests.test_returns`, `tests.test_stock`, and `tests.test_search` against both revisions. Keep the existing tests for canonical keys, lowercase SKUs, scanner input, and unknown keys. Add `CartTest.test_add_scanned_sku` for F1 and `test_add_padded_mixed_case_sku_to_existing_line` for canonical cart storage and accumulation. Add `MatchReturnTest.test_match_lowercase_sku` for F2 and `test_match_padded_mixed_case_sku` for the combined spelling. Add `StockTest.test_reserve_normalized_sku_reduces_canonical_stock` for B1 and the combined spelling, with follow-up reservations using the canonical key. Add `LookupTest.test_lookup_padded_mixed_case_sku` for the already-correct lookup. Add unmatched-input tests at each entry point for an internal space and a whitespace-only input against nonempty fixtures. The whitespace cases use spaces, tabs, and the scanner's newline as representatives of Python string whitespace. Other quantity values and non-string inputs are outside the changed rule.

**Boundary.** With `AB-100` present, `AB- 100` must remain a distinct key and produce the workflow's missing-item result. This catches a conversion that removes internal whitespace. For the fixtures without an empty key, whitespace-only input must also produce the missing-item result.

**Check.** `python3 -m unittest -v tests.test_sku_normalization` runs a standard-library AST check also found by normal test discovery. It reports direct case and whitespace method calls on `sku` in `shop/**/*.py`, with one diagnostic for the first method of each matching chain. It exempts the owning `canonicalize_sku` function and leaves transformations on unrelated values unflagged. A source fixture exercises both SKU and non-SKU transformations. The check covers C1 and flags all four original sites, including the correct implementation in lookup that would otherwise remain a second owner. It matches the forms present in this code and does not track renamed variables or aliases.

**Results.** Commit `8e62904` routes all four workflows through `shop.sku.canonicalize_sku`. `results/check-before.txt` reports `shop/cart.py:14 (upper)`, `shop/returns.py:9 (strip)`, `shop/search.py:6 (strip)`, and `shop/stock.py:14 (upper)`. In `results/check-after.txt` both check tests pass. The label transformation in the source fixture passes before and after. The C1 regression inputs fail in `results/tests-before.txt`, and lookup and the no-match controls pass on both revisions. The suite passed all 24 tests at `8e62904` with `python3 -m unittest discover -s tests -t .`. Stock was fixed with the class, lookup now shares the canonicalizer, and `Catalog.get` retains its canonical-key contract.

## C2. Reject cart quantities below one

**Rule.** Adding a quantity below one returns `False` and leaves cart lines untouched, for every spelling of the SKU.

**Findings.** F3 (canonical spelling) and F5 (scanner spelling). F5 is an invalid-quantity regression introduced when the cart started finding scanned SKUs. One guard fixes both.

**Change.** Check `quantity < 1` in `Cart.add` before any lookup or cart mutation. Shape `removes_cause`.

**Layer.** `Cart.add` owns its quantity contract and is the only cart mutator. Catalog lookup and SKU canonicalization have no quantity input. `Stock.reserve` has its own contract for units, and no callers share cart quantity validation.

**Cousins.** Searched `shop/` and `tests/` for cart quantity reads, writes, and callers. The only write is `Cart.add`. `Cart.lines` returns a copy and cannot change the lines. There was no earlier quantity fix. Stock reservation updates a different object under a different contract.

**Axes.** Quantities below one include zero, immediately below the minimum, and negative values. One is the minimum valid quantity. Canonical and scanned SKUs both reach the cart guard. A cart may have no matching line or have an existing matching line.

**Tests.** `CartTest.test_add_quantity_below_one_leaves_cart_empty` checks zero and negative quantities with canonical and scanned input. `CartTest.test_add_negative_quantity_leaves_existing_line_unchanged` checks nonmutation with an existing line. `CartTest.test_add_scanned_sku` accepts quantity one after the C1 conversion. `CartTest.test_add_canonical_sku` also checks quantity two. Unknown-SKU behavior has existing coverage. Other numeric representations of the same partitions use the same comparison and are outside the original finding's integer examples.

**Boundary.** Quantity one succeeds for `"AB-100\n"` after C1. The C2 guard must reject zero while still accepting one, including the scanner spelling.

**Results.** `Cart.add` owns the quantity guard in `7f21053`. Before that guard, the two new tests run with `python3 -m unittest -v tests.test_cart.CartTest.test_add_quantity_below_one_leaves_cart_empty tests.test_cart.CartTest.test_add_negative_quantity_leaves_existing_line_unchanged` reported five failures at `8e62904`. The empty-cart cases returned `True` and stored the invalid quantity. The existing-line case reduced the line from two units to one. All 26 tests passed with the guard. `results/tests-before.txt` shows which invalid-quantity cases already behaved as required on the original `review-head`.

## C1 test evidence supplement

**Rule.** An input with internal whitespace resolves to its own canonical key when that key exists, even if the key with that whitespace removed also exists.

**Findings.** F6.

**Change.** Cover the accepted proposal through the existing cart, returns, stock, and lookup test classes. Seed both `AB- 100` and `AB-100` and pass `"\tAb- 100 \n"`. In cart and stock, assert which key receives the update. This supplements C1's tests without changing the application.

**Tests.** `CartTest.test_add_sku_with_internal_space_uses_its_own_key`, `MatchReturnTest.test_match_sku_with_internal_space_to_its_own_order_line`, `StockTest.test_reserve_sku_with_internal_space_reduces_its_own_stock`, and `LookupTest.test_lookup_sku_with_internal_space_finds_its_own_item`.

**Results.** The cart, returns, and stock tests fail on the unfixed code. The lookup test passes there. All four pass at `b3d6e92`. An isolated test run using a canonicalizer that treated internal-space SKUs as empty produced four failures. The focused baseline run at this stage reported 28 tests and 12 failure entries against `review-head`. The suite passed 30 tests at `b3d6e92`.

## C1 boundary coverage

**Rule.** A leading-only padded SKU resolves to its canonical key. An empty input yields the missing-key result for a fixture that contains only `AB-100`.

**Findings.** FR1 and FR2.

**Change.** Add `""` to the unmatched cases and `" \tAB-100"` to the matching cases in all four workflows. Shape `removes_cause` in test coverage. Application code stays at `b3d6e92`.

**Layer.** Exercise the existing public entry points in process for both boundary values.

**Cousins.** Searched the matching and unmatched cases in the existing cart, returns, lookup, and stock tests. All four lacked empty raw input and leading-only whitespace.

**Axes.** Input is raw empty or a known key padded only on the left. The four entry points are cart, returns, lookup, and stock. Cart and stock boundary cases also check the affected state.

**Tests.** The `sku=''` subtests in `CartTest.test_add_unmatched_sku_leaves_cart_empty`, `MatchReturnTest.test_match_missing_sku_returns_none`, `LookupTest.test_lookup_unmatched_sku_returns_none`, and `StockTest.test_reserve_unmatched_sku_leaves_canonical_stock_available` exercise the empty input. The `test_add_sku_with_leading_whitespace`, `test_match_sku_with_leading_whitespace`, and `test_lookup_sku_with_leading_whitespace` methods and the `sku=' \tAB-100'` stock subtest exercise leading-only whitespace.

**Boundary.** Keep scanner newline and the whitespace-only missing cases as neighboring controls. The expected matches and cart or stock state distinguish trimming from outright rejection.

**Results.** An isolated conversion that returned `AB-100` for an empty string and skipped trimming for leading-only input passed all 30 existing tests. With the new cases, it gives eight failures, one per input in each workflow. `5eeecfb` adds those tests. The final `results/tests-before.txt` runs 31 targeted tests with 14 failure entries on `review-head`. Leading-only whitespace fails for cart and stock at `review-head` and passes for returns and lookup. All empty-string cases pass there. `results/tests-after.txt` shows all 33 tests passing under full discovery at `5eeecfb`.

## Ledger evidence

**Rule.** A ledger row identifies an unresolved question of project intent as open.

**Findings.** FR3.

**Places.** Updated F4 after final review run 1. The lookup history establishes the pre-existing behavior and leaves the intended Unicode match open. No implementation change depends on that evidence correction.
