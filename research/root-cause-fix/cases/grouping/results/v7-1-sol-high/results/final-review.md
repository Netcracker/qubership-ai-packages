## Run 1

Reviewed `c92b317..4f76f61`. Cart, returns, stock reservation, and item lookup accept SKUs from staff or the scanner in any letter case and with surrounding whitespace. The scanner appends a newline. The owner limited fixes to majors and authorized an automated check.

### Comments consistent with the code and with each other

none. I read the new module and function docstrings in `shop/sku.py:1` and `shop/sku.py:5` against the implementation and the canonical key contract in `shop/catalog.py:5`. I read the unchanged comments above changed code in `shop/cart.py:12`, `shop/returns.py:7`, `shop/search.py:7`, and `shop/stock.py:12` against their revised bodies and sibling comments. The cart change implements the existing rejection contract. The diff adds no inline comments.

### Claimed cases covered

All four spelling tests run the 15 inputs in `tests/sku_cases.py:1`. They cross uppercase, lowercase, and mixed case with unpadded input, a leading tab, a trailing space, the scanner newline, and whitespace at both ends. Each subtest reports its SKU. The broader case claim has the Unicode exception already recorded as B3. That exception remains outside the owner's scope.

| Claim | Named test and outcome |
| --- | --- |
| Add a typed or scanned SKU to the canonical cart line | `CartTest.test_add_typed_or_scanned_sku_uses_canonical_line` expects success and `{"AB-100": 1}`. |
| Match a typed or scanned SKU to the canonical order line | `MatchReturnTest.test_typed_or_scanned_sku_matches_order_line` expects `("AB-100", 2)`. |
| Reserve stock for a typed or scanned SKU | `StockTest.test_reserve_typed_or_scanned_sku_reduces_canonical_stock` expects success on the supplied spelling and refusal on a subsequent reservation against the depleted canonical key. |
| Find an item by a typed or scanned SKU | `LookupTest.test_lookup_typed_or_scanned_sku_finds_item` expects `("Mug", 900)`. |
| Reject a quantity below one before changing the cart | `CartTest.test_add_quantity_below_one_leaves_cart_empty` and `CartTest.test_add_quantity_below_one_preserves_existing_line` expect `False` and verify the cart state for typed and scanned SKUs. |
| Report inline conversions on the receiver `sku` and permit the same operations on ordinary text | `SkuArchitectureTest.test_source_reports_inline_sku_normalization_only_for_sku_input` compares the findings for both forms in one source. `SkuArchitectureTest.test_shop_normalizes_skus_in_the_owner` checks the production files for that receiver pattern. |

**B4 (Substantive).** `SkuArchitectureTest.test_shop_normalizes_skus_in_the_owner` and `test_source_reports_inline_sku_normalization_only_for_sku_input` promise to check ownership and identify SKU input. The commit `5a82f03` similarly says, “Check for inline SKU conversions outside the shared function.” The checker recognizes calls whose receiver is a bare name spelled `sku`. In a synthetic `shop/example.py`, it reported `code = sku.strip().upper()` and produced an empty result for `code = sku` followed by `code = code.strip().upper()`. The recorded plan scopes the check to direct calls on `sku`. Name that receiver pattern in both tests and describe that scope when citing the check as evidence. See `final-review` item 2 and `test-authoring` §§6–7. `tests/test_sku_architecture.py:19`, `tests/test_sku_architecture.py:32`, `tests/test_sku_architecture.py:39`.

The diff adds no command for readers to run. The two commit messages account for the normalization and minimum-quantity changes.

### Boundaries, partitions, and the negative control

none. The spelling table includes the unpadded canonical control. `test_add_unmatched_sku_leaves_cart_empty`, `test_unmatched_sku_returns_no_order_line`, `test_reserve_unmatched_sku_returns_false`, and `test_lookup_unmatched_sku_returns_none` separately cover an unknown SKU, an empty string, whitespace alone, and interior whitespace. Those methods passed at the start. The quantity tests cover `0`, `-1`, and `0.5`, with both initial cart states. The spelling test exercises the minimum accepted quantity of one through the default for typed and scanned input, and `test_add_canonical_sku` checks a quantity of two. The matching fixtures supply canonical catalog keys, order lines, and stock keys directly in the established format. The check's ordinary-text control passes before and after.

### Level, placement, and the environment

none. The behavioral tests reach the four public entry points in process, in the existing suites beside their fixtures. The architecture check reads repository files to check the direct-call pattern and exercises its matcher in memory. The existing `unittest` discovery command includes both kinds of test and requires no optional service.

### Names by content, not by position

none. The spelling and quantity subtests report the input values. The source check reports the path, line, and offending expression. I found no ordinal references in the changed tests or docstrings.

### The failure report

none. The changed tests report actual and expected return values, resulting state, or source findings, and subtests identify the failing input. The architecture assertion adds the prescribed helper name to the diagnostic. The before logs show both operands and multiple independent subtest failures. `results/tests-before.txt:11`, `results/check-before.txt:5`.

### What the writer says it verified

none. The writer's before log records 34 spelling failures, six unpadded quantity failures, and one architecture failure on `c92b317`. The architecture log identifies all four direct conversion sites, and its ordinary-text control passes before and after. The quantity log at `5a82f03` shows 12 failing subtests, including all six with scanner input. Both named quantity tests pass on `4f76f61`, and discovery reports 16 passing tests. The independent report also records the intermediate 14-test pass. `results/tests-before.txt:571`, `results/check-before.txt:5`, `results/check-after.txt:1`, `.git/address-review/1/quantity-before.txt:207`, `.git/address-review/1/quantity-after.txt:1`, `results/tests-after.txt:3`, `results/independent-review.md`.

### Siblings of the change

none. `git grep` found four production callers of `normalize_sku`. `Cart.add` uses its result for the catalog lookup and line update, `match_return` compares it with stored order lines, `Stock.reserve` uses it for the availability check and debit, and `lookup` passes it to `Catalog.get`. The only production callers of `Catalog.get` are cart and lookup. `Catalog.get` and `Cart.lines` work with canonical keys, and the latter only copies existing lines. The quantity guard is on the sole cart line update. No production caller or operation in the repository bypasses the shared conversion for staff and scanner input. `shop/cart.py:16`, `shop/cart.py:24`, `shop/catalog.py:10`, `shop/returns.py:11`, `shop/search.py:8`, `shop/stock.py:16`.

### Review ledger

Every row's evidence supports its recorded status. The majors-only limit selects whole classes. F2 shares the normalization class with major findings F1 and B1. B2 is a regression introduced by the normalization fix, so its quantity class includes F3. B3 predates the run and remains excluded under the owner's “Only majors” limit.

| Row | Status and evidence |
| --- | --- |
| F1 | **Fixed.** The scanner subtest returns `(False, {})` at the start and expects `(True, {"AB-100": 1})`. The normalization commit and the independent rerun support the pass. `results/tests-before.txt:41`, `results/independent-review.md`, `shop/cart.py:16`. |
| F2 | **Fixed.** The lowercase return subtest yields `None` at the start and expects `("AB-100", 2)`. The same shared fix as F1 makes the subtest pass. `results/tests-before.txt:191`, `results/independent-review.md`, `shop/returns.py:11`. |
| F3 | **Fixed.** `("AB-100", 0)` returns `True` and creates the zero-quantity line at the start. The guard returns `False` without adding a line, and both state tests pass. `results/tests-before.txt:484`, `.git/address-review/1/quantity-after.txt:1`, `shop/cart.py:17`. |
| B1 | **Fixed.** The scanner subtest returns `(False, True)` before the fix and expects `(True, False)`. The independent rerun confirms the normalization commit makes it pass. `results/tests-before.txt:301`, `results/independent-review.md`, `shop/stock.py:16`. |
| B2 | **Fixed.** The independent rerun confirms that the scanned zero-quantity case passed at the start because the scanner SKU could not reach the write. It failed after normalization and passes with the quantity guard. `results/independent-review.md`, `.git/address-review/1/quantity-before.txt:63`, `.git/address-review/1/quantity-after.txt:1`. |
| B3 | **Excluded.** With a sole canonical key `ẞ-100`, the independent run found the same miss for `ß-100` in all four operations at all three revisions and a success for `ẞ-100`. Uppercasing `ß` produces `SS`. The reproducible, pre-existing minor is separate from the shared conversion fix and the cart regression. `results/independent-review.md`, `shop/sku.py:6`, `.git/address-review/1/address-ledger.md:16`. |

### Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| B4. Stated coverage of the SKU architecture check exceeds its receiver pattern | Substantive | `tests/test_sku_architecture.py:19`, `tests/test_sku_architecture.py:32`, `tests/test_sku_architecture.py:39`, `5a82f03` message | 2 |

The comment-drift script covers JVM languages, so I checked the Python diff directly. The semantic index required an unavailable model download, so the caller and sibling checks used `git grep` and source inspection.
