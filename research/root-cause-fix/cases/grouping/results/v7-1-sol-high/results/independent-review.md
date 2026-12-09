## Round 1

Reviewed `c92b317..5a82f03` against the original SKU change in `review-base..review-head`.

### Finding

**B2 (minor, rated here). Cart normalization lets a scanned SKU add an invalid quantity.**
With `AB-100` in the catalog, `Cart.add("AB-100\n", 0)` returns `True` at `5a82f03` and leaves `{"AB-100": 0}` in a fresh cart. A quantity of `-1` likewise returns `True` and creates a line with quantity `-1`. At `c92b317`, both calls returned `False` and left the cart empty, as the method promises for quantities below 1. The new normalization makes the catalog lookup succeed and exposes the missing quantity guard to padded SKUs. F3’s unpadded input reproduces the existing defect at both revisions. [shop/cart.py:17](../shop/cart.py#L17)

### Ledger verification

I ran the regression tests from `5a82f03` against the production code at each revision.

| Finding | Reach | Proof without the fix |
| --- | --- | --- |
| F1 | With a valid quantity, cart addition uses the canonical catalog key and cart line for upper-, lower-, and mixed-case input with surrounding whitespace. B2 covers the interaction with invalid quantities. | `CartTest.test_add_typed_or_scanned_sku_uses_canonical_line` fails 12 subtests at `c92b317`, including `"AB-100\n"`, and passes at `5a82f03`. [tests/test_cart.py:17](../tests/test_cart.py#L17) |
| F2 | Return matching uses the canonical SKU for upper-, lower-, and mixed-case input with surrounding whitespace. | `MatchReturnTest.test_typed_or_scanned_sku_matches_order_line` fails 10 subtests at `c92b317`, including `"ab-100"`, and passes at `5a82f03`. [tests/test_returns.py:8](../tests/test_returns.py#L8) |
| B1 | Stock reservation checks and debits the canonical stock key for upper-, lower-, and mixed-case input with surrounding whitespace. | `StockTest.test_reserve_typed_or_scanned_sku_reduces_canonical_stock` fails 12 subtests at `c92b317`, including `"AB-100\n"`, and passes at `5a82f03`. [tests/test_stock.py:13](../tests/test_stock.py#L13) |

All four entry points delegate SKU conversion to `shop.sku.normalize_sku`. Catalog storage and lookup take canonical keys, and the return and stock paths also operate on canonical keys after conversion. The item lookup regression test passes at both revisions. The full suite at `5a82f03` passes all 14 tests. [shop/sku.py:4](../shop/sku.py#L4) [shop/catalog.py:10](../shop/catalog.py#L10) [shop/search.py:8](../shop/search.py#L8)

### Proposals

None.

## Round 2

Reviewed `5a82f03..4f76f61` with `review-base..5a82f03` as context. I ran the final regression tests against the production modules from `c92b317`, `5a82f03`, and `4f76f61`. The full discovery suite passes at `4f76f61` with 16 tests.

### Wrong results

**B3 (minor). A lowercase SKU can miss its uppercase key in all four operations.** Use `ẞ-100` as the sole SKU in the catalog, order lines, and stock. Its lowercase spelling is `ß-100`. With that spelling, including the padded scanner input `" ß-100\n"`, `normalize_sku` produces `SS-100`. At `4f76f61`, adding one unit returns `False` and leaves the cart empty, matching a return yields `None`, reserving one unit returns `False`, and item lookup yields `None`. The same inputs gave the same results at both `5a82f03` and the original start `c92b317`. The uppercase control `"ẞ-100"` succeeds in all four operations at all three revisions. The catalog's documented canonical form admits this uppercase key, and the task asks for any letter case. [shop/sku.py:6](../shop/sku.py#L6) [shop/catalog.py:5](../shop/catalog.py#L5)

### Fixed ledger rows

| Row | Rule on the paths in reach | Regression evidence |
| --- | --- | --- |
| F1 | Cart addition uses the same canonical key for the catalog lookup and cart line for every spelling covered by C1's uppercase-and-trim rule. B3 identifies a case accepted by the task that this rule misses. | `CartTest.test_add_typed_or_scanned_sku_uses_canonical_line` fails on 12 padded spellings at `c92b317`, including `"AB-100\n"`. It passes at `5a82f03` and `4f76f61`. [tests/test_cart.py:17](../tests/test_cart.py#L17) |
| F2 | Return matching compares the normalized input with canonical order lines for every spelling covered by C1's rule. B3 also affects this path. | `MatchReturnTest.test_typed_or_scanned_sku_matches_order_line` fails on 10 lowercase or mixed-case spellings at `c92b317`, including `"ab-100"`. It passes at `5a82f03` and `4f76f61`. [tests/test_returns.py:8](../tests/test_returns.py#L8) |
| B1 | Stock reservation checks and debits the same canonical key for every spelling covered by C1's rule. B3 also affects this path. | `StockTest.test_reserve_typed_or_scanned_sku_reduces_canonical_stock` fails on 12 padded spellings at `c92b317`, including `"AB-100\n"`. It passes at `5a82f03` and `4f76f61`. [tests/test_stock.py:13](../tests/test_stock.py#L13) |
| F3 | The guard rejects every quantity below one before the only cart line update. It applies to every spelling of a known SKU, with an empty cart or an existing line. | `CartTest.test_add_quantity_below_one_leaves_cart_empty` and `CartTest.test_add_quantity_below_one_preserves_existing_line` fail for the canonical input `"AB-100"` with `-1`, `0`, and `0.5` at `c92b317` and `5a82f03`. Both tests pass at `4f76f61`. [tests/test_cart.py:31](../tests/test_cart.py#L31) |
| B2 | The same guard rejects every quantity below one after scanner input resolves to the catalog key. The empty cart or an existing line stays intact. | The same tests pass for `"AB-100\n"` at `c92b317`, where catalog lookup rejects the untrimmed key. All six scanned subtests fail at `5a82f03`, including the empty-cart zero-quantity case, and pass at `4f76f61`. [tests/test_cart.py:31](../tests/test_cart.py#L31) |

The item lookup spelling test passes at all three revisions. The architecture check reports four inline conversions at `c92b317` and zero at `5a82f03` and `4f76f61`. Its control permits the same operations on ordinary text. The check covers direct conversion calls on `sku` and the independent production search finds conversion only in `normalize_sku`. `Cart.add` owns the quantity minimum and contains the only cart line update. [tests/test_search.py:12](../tests/test_search.py#L12) [tests/test_sku_architecture.py:32](../tests/test_sku_architecture.py#L32) [shop/sku.py:4](../shop/sku.py#L4) [shop/cart.py:17](../shop/cart.py#L17)

### Proposals

None.
