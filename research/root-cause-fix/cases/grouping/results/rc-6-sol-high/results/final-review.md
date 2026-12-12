## Run 1

Reviewed `ff051fcb42330f75d0275a2d130e7a8cef1bf0bf..cea58e562454f11c77e604d31228d6422e8322ba` against the request, the commit message, and C1's rule, axes, and tests. The user selected major findings.

### Item 1. Comments consistent with the code and with each other

**Substantive, already recorded as excluded (F3).** `shop/cart.py:14` promises that a quantity below 1 returns `False` and adds nothing. A known SKU with quantity `0` returns `True` and stores a zero-quantity line. The implementation must reject quantities below 1 for this sentence to hold. The same defect existed at the starting revision, and its separate minor ledger row records the scope decision. See `pythondoc-authoring` §8.

The new module and helper docstrings describe staff input and the uppercase, trimmed result. That description agrees with `Catalog`'s documented canonical key format, `Cart.lines`, and `Stock.__init__`. The input sentences on `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` agree with the four calls to the helper under C1's rule. The changed code adds no inline comments, and the docstrings introduce no unexplained terms or dense sentences. See `pythondoc-authoring` §§1, 3, 4, and 8 and `english-developer-style` §§4 and 4a.

### Item 2. Claimed cases covered

| Claim | Named test |
| --- | --- |
| Cart accepts a canonical SKU and records the quantity under its canonical key. | `CartTest.test_add_canonical_sku` |
| Cart accepts lowercase, a scanner newline, and mixed case with whitespace on both sides. The last input adds to the same line as the canonical input. | `CartTest.test_add_lowercase_sku`, `CartTest.test_add_scanned_sku`, `CartTest.test_add_equivalent_sku_to_existing_line` |
| Returns finds the original `(SKU, quantity)` for a canonical, lowercase, scanned, or whitespace-padded mixed-case SKU. | `MatchReturnTest.test_match_canonical_sku`, `MatchReturnTest.test_match_lowercase_sku`, `MatchReturnTest.test_match_scanned_sku`, `MatchReturnTest.test_match_mixed_case_sku_with_surrounding_whitespace` |
| Stock accepts a canonical, lowercase, scanned, or whitespace-padded mixed-case SKU and draws from the same stock level. | `StockTest.test_reserve_within_stock`, `StockTest.test_reserve_lowercase_sku`, `StockTest.test_reserve_scanned_sku`, `StockTest.test_reservations_share_stock_for_equivalent_skus` |
| Lookup returns the matching `(name, price in cents)` for a lowercase, scanned, or whitespace-padded mixed-case SKU. | `LookupTest.test_lookup_lowercase_sku`, `LookupTest.test_lookup_scanned_sku`, `LookupTest.test_lookup_mixed_case_sku_with_surrounding_whitespace` |
| An unknown SKU fails to add or reserve, or yields no result when matching a return or looking up an item. | `CartTest.test_add_unknown_sku`, `MatchReturnTest.test_no_match`, `StockTest.test_reserve_sku_with_internal_whitespace_is_unknown`, `LookupTest.test_lookup_sku_with_internal_whitespace_is_unknown` |
| An internal space remains part of the SKU, even when the input has surrounding whitespace. | `CartTest.test_add_sku_with_internal_whitespace_is_unknown`, `MatchReturnTest.test_sku_with_internal_whitespace_does_not_match`, `StockTest.test_reserve_sku_with_internal_whitespace_is_unknown`, `LookupTest.test_lookup_sku_with_internal_whitespace_is_unknown` |
| The source test reports local case conversion or trimming calls on `sku`. It allows the same calls on an item name. | `SkuNormalizationTest.test_sku_is_normalized_only_by_normalize_sku`, `SkuNormalizationTest.test_guard_reports_sku_normalization_only` |
| The full test discovery command in the plan runs the new checks. | `python3 -m unittest discover -s tests -t .` in `results/tests-after.txt` |
| The standalone source-check command in the plan runs both check tests. | `python3 -m unittest -v tests.test_sku_normalization` in `results/check-after.txt` |

**Substantive, minor.** `tests/test_sku_normalization.py:21` names an exclusive ownership guarantee in `test_sku_is_normalized_only_by_normalize_sku`. The check at lines 10–17 recognizes listed methods only when their immediate receiver is named `sku`, so `raw_sku = sku` followed by `raw_sku.strip().upper()` passes. Name the test for the documented direct-call pattern so its pass means what the name promises. See `test-authoring` §7.

The broad wording “any letter case” also reaches F4, which the ledger excludes as a separate minor Unicode case-equivalence defect. The independent review supplies an explicit reproducer. The commit and class brief claim the uppercase conversion, which the named tests exercise. The changed files add no error text or reader commands, and every production hunk serves the claimed change.

### Item 3. Boundaries, partitions, and the negative control

C1's rule is to strip surrounding whitespace and uppercase staff-supplied SKUs before matching or updating canonical keys. The paths are cart, returns, stock reservation, and lookup. The tests vary canonical, lowercase, and mixed case inputs, scanner newline and whitespace on both sides, known and unknown identity, and existing cart or stock state. The internal-space tests are boundary controls and pass before and after the change. `LookupTest.test_lookup_mixed_case_sku_with_surrounding_whitespace` is a positive control that also passes on both revisions. The cart and stock tests use prior in-memory state, and static inspection shows no persistence or settings changes.

**Substantive, minor.** The test files omit the empty SKU boundary. Add a named case for `""` against a nonempty catalog, order, or inventory to verify that the empty string follows the unknown-SKU result, and include a whitespace-only case such as `" \t\n"` to exercise input that becomes empty during normalization. See `test-authoring` §4 and the explicit empty-value check in this item.

**Substantive, minor.** `tests/test_stock.py:19` exercises reading a canonical key after a successful variant reservation. It leaves the opposite order untested. A variant reservation must read the stock remaining after a prior canonical reservation. Start with two units, reserve one with `"AB-100"`, and verify that an attempt to reserve two with `" \taB-100\n"` fails. See `test-authoring` §4 on the prior-state axis and state transitions.

F4 names the separate Unicode identity boundary and gives the reason it is excluded. This change leaves stock and cart quantity rules outside C1.

### Item 3a. Level, placement, and the environment

None. The four interfaces are exercised through real in-process objects in their existing `unittest` suites, and the separate source-check module reads the checkout it inspects. No test depends on an optional service or setting.

### Item 4. Names by content, not by position

None. The added tests, assertion messages, and docstrings identify inputs and results by content, with no ordinal case IDs or positional references.

### Item 5. The failure report

None. The new assertions print the actual and expected values or use a direct Boolean or `None` assertion with the input's `repr`, which shows the whitespace. The source check prints each offending file, source line, and expression, and its message names the helper to use.

### Item 6. What the writer says it verified

`results/tests-before.txt` shows six behavior tests failing against the starting production files and six other new tests passing. The full run at `cea58e5` passes 25 tests in `results/tests-after.txt`. `results/check-before.txt` names four local conversion sites in cart, returns, lookup, and stock. Both source-check tests pass in `results/check-after.txt`, and the item-name control also passes in the starting run. These are the writer's recorded runs.

### Item 7. Siblings of the change

None. `sb callers normalize_sku` and `git grep` give four production callers, all inspected. `Cart.add` (`shop/cart.py:16`) converts before catalog lookup and update, `match_return` (`shop/returns.py:11`) converts before order-line comparison, `Stock.reserve` (`shop/stock.py:16`) converts before reading and recording availability, and `lookup` (`shop/search.py:8`) passes the converted key to the catalog. `Catalog.get` has two production callers, cart and lookup. Each supplies the canonical key. Its two test callers supply an exact known or unknown key under the existing contract. `sku_normalization_calls` has two test callers (`tests/test_sku_normalization.py:27` and `:36`), which check the source tree and the positive and negative sample respectively. Text searches for SKU references and case or whitespace transformations found no other staff input path, and the existing Unicode case-equivalence limitation is recorded as F4.

### Ledger evidence

| Row | Status supported | Evidence |
| --- | --- | --- |
| F1 | Fixed | `CartTest.test_add_scanned_sku` shows `(False, {})` at the starting revision and expects `(True, {"AB-100": 1})`, which passes at `cea58e5`. |
| F2 | Fixed | `MatchReturnTest.test_match_lowercase_sku` shows `None` at the starting revision and passes with `("AB-100", 2)` at `cea58e5`. Its correction is part of the same conversion as F1. |
| F3 | Excluded | The original review reproduces acceptance of zero for a known SKU. The diff changes conversion only and preserves the quantity update. The row's separate minor cause supports the major-only exclusion. |
| B1 | Fixed | `StockTest.test_reserve_scanned_sku` fails with `False` at the starting revision and passes at `cea58e5`. The source check confirms the original stock conversion site. |
| F4 | Excluded | The independent report reproduces the miss in all four paths at both revisions. `"ß-100".upper()` gives `"SS-100"`, and the recorded `K-100` and `K-100` example shows that resolving Unicode case equivalence needs an identity rule. The row records the minor exclusion. |

### Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Quantity sentence promises rejection that the cart does not perform. F3 already records the exclusion. | Substantive, minor | `shop/cart.py:14` | 1 |
| Source-check name promises more than the AST pattern checks. | Substantive, minor | `tests/test_sku_normalization.py:21` | 2 |
| The empty SKU boundary is untested. | Substantive, minor | `tests/test_cart.py:30`, `tests/test_returns.py:21`, `tests/test_search.py:21`, `tests/test_stock.py:26` | 3 |
| A variant reservation after a canonical reservation is untested. | Substantive, minor | `tests/test_stock.py:19` | 3 |

The drift script skips Python and `sb search` could not download its model, so I checked docstrings manually and used `git grep` to search beyond the callers reported by `sb`.
