# Independent review

## Round 1

I reviewed `e6a22a0..8e62904` with `review-base..review-head` as request context. All 24 tests pass at HEAD. I also ran the named regressions and the source check with the same tests against isolated copies of both revisions.

### Findings

- **Major if the SKU alphabet permits Unicode. A lowercase scan can select a different item.** The shared conversion maps `ß-100` to `SS-100` and maps `ẞ-100` to itself. With only `ẞ-100` present, input `ß-100` produces no match in all four workflows at both revisions. With both uppercase keys present, scanning `"ß-100\n"` at HEAD adds `SS-100` to the cart, returns its order line, deducts its stock, and looks up its catalog entry. The starting revision rejects the scan in cart, returns, and stock, and already looks up `SS-100`. Without the newline, the starting revision already selects `SS-100` in cart, stock, and lookup, while returns produces no match. The planned Python uppercase conversion leaves this gap in the request’s any-letter-case wording. The catalog contract gives no ASCII restriction. The choice of case equivalence and collision handling is separate from sharing the conversion. [shop/sku.py:3](../shop/sku.py#L3) · [shop/catalog.py:5](../shop/catalog.py#L5)
- **Minor regression in the excluded quantity-validation class F3. A padded SKU reaches the cart mutation with an invalid quantity.** With `AB-100` in the catalog, `Cart.add("AB-100\n", 0)` returns `True` and leaves `{"AB-100": 0}` at HEAD. The starting revision returns `False` and leaves `{}`. Quantity `-1` has the same change and leaves `{"AB-100": -1}` at HEAD. The starting revision already accepts those quantities with the canonical spelling. The missing quantity guard is the separate defect recorded in F3. [shop/cart.py:14](../shop/cart.py#L14) · [shop/cart.py:19](../shop/cart.py#L19)

### Fixed ledger rows

Each named regression fails with the starting production code and passes at HEAD. For keys whose case variants share the same Python uppercase form, the rule holds across each row’s path, including inputs beyond the original report.

| Row | Reach and result | Named regression |
| --- | --- | --- |
| F1 | Cart normalizes lowercase, scanner input, and padded mixed case. A padded addition increments the existing canonical line. | `CartTest.test_add_scanned_sku` changes from `(False, {})` to `(True, {"AB-100": 1})`. |
| F2 | `match_return` finds a canonical order line for lowercase and padded mixed-case input, and continues to accept the scanner newline. | `MatchReturnTest.test_match_lowercase_sku` changes from `None` to `("AB-100", 2)`. |
| B1 | Stock resolves lowercase, scanner input, and padded mixed case to the canonical level. The follow-up reservations confirm the deduction and depletion. | Both subtests of `StockTest.test_reserve_normalized_sku_reduces_canonical_stock` change from `(False, True, True)` to `(True, True, False)`. |

Lookup applies the same rule at both revisions. With only `AB-100` stored, the internal-space and whitespace-only inputs produce the expected missing-item result in all four workflows at both revisions. I also verified that HEAD resolves `"\tAb- 100 \n"` to a stored `AB- 100` when `AB-100` is present as a separate key. [tests-before.txt](tests-before.txt) · [tests-after.txt](tests-after.txt)

### Normalization owner

`Cart.add`, `match_return`, `Stock.reserve`, and `lookup` all call `canonicalize_sku` before comparing or using a key. The catalog performs an exact lookup on the canonical key. I found no other production conversion in reach. The AST check reports the four original call sites at the start, including the already-correct lookup, and passes at HEAD. Its non-SKU control passes at both revisions. The check covers direct method calls on `sku` and skips aliases. [shop/cart.py:16](../shop/cart.py#L16) · [shop/returns.py:11](../shop/returns.py#L11) · [shop/stock.py:16](../shop/stock.py#L16) · [shop/search.py:8](../shop/search.py#L8) · [shop/catalog.py:12](../shop/catalog.py#L12) · [check-before.txt](check-before.txt) · [check-after.txt](check-after.txt)

### Proposals

- Define the supported SKU alphabet and how to resolve stored keys that compare equal under the chosen case rule before changing that rule.
- Add the positive internal-space case using distinct `AB- 100` and `AB-100` keys. The existing missing-item tests catch a conversion that removes the space. The positive case would also catch an implementation that rejects SKUs containing an internal space.

## Round 2

Reviewed `8e62904..b3d6e92` with `review-base..8e62904` as request context. I ran the HEAD regression tests against isolated copies of `review-head`, `8e62904`, `7f21053`, and HEAD. The complete HEAD suite passed all 30 tests.

### Wrong results

None found in the classes reviewed. At `8e62904`, adding zero or negative units with either the canonical or scanned SKU returned `True` and inserted the invalid quantity. Adding negative units via a scan to an existing cart line reduced its quantity from two to one. HEAD returns `False` and preserves the cart in all five cases. At `review-head`, the canonical cases already failed the contract, and the scanner cases returned `False` because the SKU lookup missed. [Cart.add](../shop/cart.py#L11) [Quantity regression tests](../tests/test_cart.py#L42)

### Fixed ledger rows

| Row | Reach of the rule | Named test without the fix |
| --- | --- | --- |
| F1 | C1 holds across cart, returns, stock reservation, and lookup for input strings and canonical stored keys. | `CartTest.test_add_scanned_sku` fails at `review-head` with `(False, {})`. It passes at the round start and HEAD. |
| F2 | C1 holds across the same four entry points. | `MatchReturnTest.test_match_lowercase_sku` returns `None` at `review-head`. It passes at the round start and HEAD. |
| B1 | C1 holds across the same four entry points. | Both spellings in `StockTest.test_reserve_normalized_sku_reduces_canonical_stock` produce `(False, True, True)` at `review-head`. Both pass at the round start and HEAD. |
| F3 | C2 applies to every SKU spelling and cart state because the guard runs before lookup and mutation. | The canonical zero case in `CartTest.test_add_quantity_below_one_leaves_cart_empty` fails at `review-head` and the round start with `(True, {"AB-100": 0})`. It passes at HEAD. |
| F5 | C2 applies to canonical and scanned spellings, with both empty and existing cart lines. | The scanner cases in `CartTest.test_add_quantity_below_one_leaves_cart_empty` and `CartTest.test_add_negative_quantity_leaves_existing_line_unchanged` fail at the round start and pass at HEAD. They pass at `review-head` because the lookup misses. |
| F6 | C1 preserves internal whitespace across all four entry points. The tests exercise distinct stored keys for `AB- 100` and `AB-100`. | At `review-head`, `CartTest.test_add_sku_with_internal_space_uses_its_own_key`, `MatchReturnTest.test_match_sku_with_internal_space_to_its_own_order_line`, and `StockTest.test_reserve_sku_with_internal_space_reduces_its_own_stock` fail. `LookupTest.test_lookup_sku_with_internal_space_finds_its_own_item` passes there. All four pass at the round start and HEAD. All four fail with a temporary canonicalizer that removes internal whitespace. |

### Ownership

- C1. `canonicalize_sku` is the sole owner of SKU conversion in reach. Cart, returns, stock, and lookup each use its result. Catalog access, order-line matching, and stock access compare canonical keys directly. The AST check covers direct normalization calls on `sku`, the form used at the four original sites. [Canonicalizer](../shop/sku.py#L1) [AST check](../tests/test_sku_normalization.py#L12)
- C2. `Cart.add` is the sole cart mutator and the only place in reach that decides whether a cart quantity is below one. Stock reservation compares available stock with requested units under its own contract. [Cart guard](../shop/cart.py#L16) [Stock reservation](../shop/stock.py#L11)

### Proposals

None.
