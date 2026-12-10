# Plan for fixture/grouping request 1

## C1. Canonical form of a typed or scanned SKU

**Rule.** Cart, returns, stock reservation, and item lookup treat a staff-supplied SKU as its uppercase form with surrounding whitespace removed.

**Findings.** F1 and F2 report incomplete normalization in the cart and returns. B1 records the same defect in stock reservation. The independent quantity defect F3 is outside the major-only limit.

**Change.** Add `shop.sku.normalize_sku` and call it from `Cart.add`, `match_return`, `Stock.reserve`, and `lookup`. The smaller edit would complete each faulty expression and keep lookup's existing expression. Use the shared function because all four paths are in the request and compute one property. Shape `removes_cause`.

**Layer.** `shop.sku.normalize_sku` owns conversion at the four input boundaries. A type requirement would change the interfaces accepting staff-supplied strings. `Catalog.get`, stock levels, and order lines already use canonical keys.

**Cousins.** Searched SKU names, lookups and comparisons, calls to string case and whitespace methods, and their Git history in `shop` and `tests`. `Stock.reserve` repeats the cart's incomplete conversion. `lookup` computes both operations correctly and will use the shared function. `Catalog.get` consumes canonical SKUs and performs an exact key lookup. The stored keys in catalog, cart, stock, and order lines use the same canonical representation. The history shows the local expressions first appeared in this request, with no earlier fixes.

**Axes.** Path (cart, returns, stock reservation, item lookup). Input (canonical, lower or mixed case, scanner newline, whitespace on both ends). Identity (known key, unknown key, or internal whitespace that would change the key if removed). State (fresh cart or stock and a prior operation on the same key).

**Tests.** Use existing `unittest` suites. `CartTest.test_add_scanned_sku`, `MatchReturnTest.test_match_lowercase_sku`, and `StockTest.test_reserve_scanned_sku` cover the three defects with the observed inputs. `CartTest.test_add_equivalent_sku_to_existing_line`, `MatchReturnTest.test_match_mixed_case_sku_with_surrounding_whitespace`, `StockTest.test_reservations_share_stock_for_equivalent_skus`, and `LookupTest.test_lookup_mixed_case_sku_with_surrounding_whitespace` cover mixed case with a leading tab and trailing newline. The cart and stock tests verify the shared key through accumulating units and depleting stock. The existing canonical, lowercase, scanner, and unknown cases continue to exercise the same contracts. `test_add_sku_with_internal_whitespace_is_unknown`, `test_sku_with_internal_whitespace_does_not_match`, `test_reserve_sku_with_internal_whitespace_is_unknown`, and `test_lookup_sku_with_internal_whitespace_is_unknown` cover the boundary. This uses representative whitespace and case forms, whose expected results follow from the documented canonical format. The shared function makes repeating every case and whitespace combination across paths unnecessary.

**Boundary.** `" \tAB- 100\n"` must remain distinct from `"AB-100"`. Matching it would make a SKU with an internal space identify a different item.

**Check.** `tests.test_sku_normalization.SkuNormalizationTest` uses Python's AST to report string case conversion and whitespace trimming calls on a receiver named `sku` in `shop` outside the owner. For a chain it reports the call on `sku`, which identifies the site once. Its sample contains both a SKU transformation and equivalent processing of an item name, which the check allows. Covers C1. Runs in `python3 -m unittest discover -s tests -t .`. Isolate with `python3 -m unittest -v tests.test_sku_normalization`.

**Starting tests.** `python3 -m unittest discover -s tests -t .` passed all 12 tests at `review-head`.

**Results.** Commit `cea58e5` applies the shared owner to all four paths. The source check at `review-head` reports one local conversion each in cart, returns, item lookup, and stock reservation. At `cea58e5` it reports none. Its item-name control passes in both runs. Stock reservation now strips the scanner newline. Item lookup used the complete conversion before the fix and retains the same behavior through the owner. `Catalog.get` remains the exact lookup of a canonical key.

At the first commit, 13 added tests were run against the production files at `review-head`. Six behavior tests and the source check failed, and six passed. All 25 tests passed with the fix.

### Test evidence from final review

**Findings.** F5, F6, and F7 refine the tests for C1. Final review reconfirmed the existing F3 exclusion.

**Rule.** The source test's name describes its direct-call pattern. Blank input yields the unknown-SKU result when the stored keys are nonempty. A variant reservation uses the stock remaining after a canonical reservation.

**Change and layer.** In `tests/test_sku_normalization.py`, name the source-tree test for direct calls outside the SKU module. Add named empty and whitespace-only subtests next to each entry point's existing unknown SKU controls. Extend the existing stock suite with a canonical reservation followed by a variant request for either the remaining unit or more than remains. These changes complete C1's evidence at the existing test interfaces.

**Tests and boundary.** `test_no_direct_sku_normalization_outside_sku_module` still reports the four original calls and preserves the item-name control. Each blank-input test uses a known nonempty stored SKU. `StockTest.test_variant_reservation_uses_remaining_stock` checks acceptance at the remaining quantity and rejection one unit beyond it. Check test effectiveness in an isolated copy by routing blank input to an existing SKU, then by making the variant reservation either reject or reread the original stock after a canonical reservation.

**Results.** Commit `ccf14ba` addresses F5, F6, and F7 after the final review. The final 18 added tests run against an archive of `review-head` with the new tests copied in. Seven behavior tests and the source check fail there. The renamed source check gives the same four diagnostics and passes at HEAD with its control. All 30 tests pass at HEAD. Logs are in `results/tests-before.txt`, `results/tests-after.txt`, `results/check-before.txt`, and `results/check-after.txt`.

The original 25-test suite passed in each of three isolated runs with deliberate production faults. With the new tests, routing an empty normalized SKU to a known item fails the empty and whitespace-only subtests for each public interface. Reading starting stock for a variant request fails the attempt for two units with one left. Rejecting a variant request after a canonical reservation fails the attempt for the remaining unit. The production code at HEAD is the same as in `cea58e5`.
