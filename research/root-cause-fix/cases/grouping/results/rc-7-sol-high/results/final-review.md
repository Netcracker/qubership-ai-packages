# Final review

## Run 1

Reviewed `e6a22a0..b3d6e92` with `review-base..review-head` as request context. The request covers cart additions, returns, stock reservations, and item lookup for typed and scanned SKUs in any letter case and with surrounding whitespace, including the scanner's trailing newline.

### Item 1. Comments consistent with the code and with each other

None. I compared the Python members at both revisions and read the unchanged docstrings for `Cart.add`, `match_return`, `lookup`, and `Stock.reserve` alongside the stored-key contracts. The quantity guard makes the existing cart docstring's below-one outcome true. The new `canonicalize_sku` docstring states the result of the conversion and agrees with the catalog's uppercase and surrounding-whitespace rules. No inline or test comments were added. I checked the summary and contract against `pythondoc-authoring` §§1, 3, and 4, and the wording and vocabulary against `english-developer-style` §§4 and 4a.

### Item 2. Claimed cases covered

| Claimed case | Named tests |
| --- | --- |
| Canonical stored keys and typed case variants | `CartTest.test_add_canonical_sku`, `CartTest.test_add_lowercase_sku`, `MatchReturnTest.test_match_canonical_sku`, `MatchReturnTest.test_match_lowercase_sku`, `StockTest.test_reserve_within_stock`, `StockTest.test_reserve_lowercase_sku`, and `LookupTest.test_lookup_lowercase_sku`. The Unicode identity question is recorded in the ledger check below. |
| Scanner newline | `CartTest.test_add_scanned_sku`, `MatchReturnTest.test_match_scanned_sku`, the scanner subtest of `StockTest.test_reserve_normalized_sku_reduces_canonical_stock`, and `LookupTest.test_lookup_scanned_sku`. |
| Mixed case with whitespace on both sides | `CartTest.test_add_padded_mixed_case_sku_to_existing_line`, `MatchReturnTest.test_match_padded_mixed_case_sku`, the padded subtest of `StockTest.test_reserve_normalized_sku_reduces_canonical_stock`, and `LookupTest.test_lookup_padded_mixed_case_sku`. |
| Missing key with an internal space or an input that trims to an empty key | `CartTest.test_add_unmatched_sku_leaves_cart_empty`, `MatchReturnTest.test_unmatched_whitespace_sku_finds_no_order_line`, `StockTest.test_reserve_unmatched_sku_leaves_canonical_stock_available`, and `LookupTest.test_lookup_unmatched_sku_returns_none`. The raw empty-string boundary is recorded in item 3. |
| Stored key with an internal space when the unspaced key also exists | `CartTest.test_add_sku_with_internal_space_uses_its_own_key`, `MatchReturnTest.test_match_sku_with_internal_space_to_its_own_order_line`, `StockTest.test_reserve_sku_with_internal_space_reduces_its_own_stock`, and `LookupTest.test_lookup_sku_with_internal_space_finds_its_own_item`. The tests check the selected result and the affected cart or stock entry. |
| Quantity below one returns `False` and leaves the cart intact | `CartTest.test_add_quantity_below_one_leaves_cart_empty` covers zero and negative quantities using canonical and scanned input. `CartTest.test_add_negative_quantity_leaves_existing_line_unchanged` covers a scanned negative quantity with an existing line. |
| Valid cart additions and insufficient stock | `CartTest.test_add_scanned_sku` accepts the default quantity of one, `CartTest.test_add_canonical_sku` accepts two, and `StockTest.test_reserve_within_stock` checks success and refusal as units run out. |
| Source check for duplicated case and whitespace operations | `SkuNormalizationTest.test_only_canonicalizer_normalizes_sku` checks the application tree, and `SkuNormalizationTest.test_reports_sku_normalization_and_allows_label_normalization` distinguishes direct operations on `sku` from the same operations on `label`. The plan records the check's direct-call scope. |

The diff adds no reader-facing commands or error text. The existing README discovery command covers the new test modules. The plan's targeted AST command has matching before and after logs. The commit messages account for the behavior and test changes, and the test classes add no comment claims.

### Item 3. Boundaries, partitions, and the negative control

The SKU rule resolves the uppercase key after removing whitespace at its ends and preserving internal characters apart from case. Its axes are the workflow, the input spelling, and whether the resulting key exists. The internal-space tests cover distinct matching and missing keys, and the whitespace-only tests cover an input that becomes empty. The canonical cart, return, and stock cases and the already-working lookup and missing-item cases are controls that pass at `review-head`. The fixtures supply canonical catalog, order, and stock keys in the same form the starting implementation used.

The cart quantity rule refuses a quantity below one without mutating the cart. Its axes are the quantity, whether the request uses a spelling that previously reached the update, and whether the cart already contains the line. The tests cover zero and negative quantities, the accepted boundary of one, the neighboring accepted value of two, and both empty and existing lines. The scanner invalid-quantity cases pass at `review-head`, fail once SKU matching admits the scan at `8e62904`, and pass with the guard. The change introduces no settings, time limits, wait loops, or persisted-format changes.

- **FR1, substantive.** The four unmatched-SKU tests use whitespace-only and internally spaced strings, so none exercises raw `""`. A defect that treats an already-empty string specially would escape these tests. Add `""` to the existing no-match cases and retain the existing outcome and mutation assertions. See `test-authoring` §4 and `tests/test_cart.py:59`, `tests/test_returns.py:27`, `tests/test_search.py:25`, and `tests/test_stock.py:38`.
- **FR2, substantive.** Every successful test with leading whitespace also supplies trailing whitespace. A conversion that trims the whole string only when it detects trailing whitespace would pass the tests and fail a typed SKU such as `" AB-100"`. Add a successful case with leading whitespace alone to cover that boundary of the shared conversion. See `test-authoring` §4, `shop/sku.py:3`, and the mixed-case tests in item 2.

### Item 3a. Level, placement, and the environment

None. Each behavioral test calls the public entry point in process alongside its existing tests. The source check reads local Python files because its subject is the source tree. The standard-library tests have no optional service or platform prerequisites, and the repository defines no CI matrix.

### Item 4. Names by content, not by position

None. I checked the new names, subtest labels, and assertion text. The subtests report the actual SKU and, where applicable, the quantity. Source line numbers in the AST check identify the locations of the reported calls.

### Item 5. The failure report

None. The new equality and absence assertions print the observed results, with state included for cart and stock. The source check prints each violation's file, line, and method, and the subtests identify inputs by value. I checked the changed assertions against `test-authoring` §7 and the recorded `unittest` output.

### Item 6. What the writer says it verified

The writer supplied red and green evidence. `results/tests-before.txt` reports 12 failures over 28 targeted tests against `review-head`. These include the intended cart, return, stock, invalid-quantity, internal-space, and source-check failures. `results/tests-after.txt` reports 30 passing tests under full discovery at `b3d6e92`. The targets in the before run omit the two catalog tests. `results/check-before.txt` identifies the four original direct conversions, and `results/check-after.txt` shows both source-check tests passing. `.git/address-review/1/quantity-before.txt` records the five cart quantity failures at `8e62904`, and `.git/address-review/1/boundary-mutation.txt` records all four internal-space tests failing against a conversion that treats those SKUs as empty. These outputs identify the behavioral mismatches and the source locations. I did not rerun the suite to supply writer evidence.

### Item 7. Siblings of the change

None. The committed call-site search found four production callers of `canonicalize_sku`. `Cart.add` and `Stock.reserve` had omitted trimming, `match_return` had omitted uppercasing, and `lookup` already applied both. All four use the shared function. `Catalog.get` is called by cart and lookup with the resulting canonical key, and its two direct catalog tests exercise exact-key lookup. The order-line and stock comparisons use canonical stored keys. `Cart.add` is the sole cart mutator, and the stock operation decides whether enough units are available under its own contract. I found no other production path applying SKU case or whitespace conversion. The change adds no registry member or troubleshooting instruction that needs a matching entry.

### Ledger evidence

| Row | Evidence for the recorded status |
| --- | --- |
| F1 | Supported as fixed. `CartTest.test_add_scanned_sku` reproduces `(False, {})` at the start. `8e62904` adds the successful canonical cart update. |
| F2 | Supported as fixed. `MatchReturnTest.test_match_lowercase_sku` gets `None` at the start and resolves the canonical order line after `8e62904`. |
| B1 | Supported as fixed. The scanner subtest of `StockTest.test_reserve_normalized_sku_reduces_canonical_stock` changes from `(False, True, True)` to `(True, True, False)` at `8e62904`, showing the deduction. |
| F3 | Supported as fixed. The canonical zero case returns `True` and creates the zero line at the start. The guard in `7f21053` makes the documented refusal pass. F5 establishes why the same guard belongs in this run. |
| F4 | The evidence for the disputed status is insufficient. See FR3 below. |
| F5 | Supported as fixed. The scanner cases pass at the start, fail in the intervening revision, and pass after `7f21053`. The red evidence covers creation of an invalid line and reduction of an existing line. |
| F6 | Supported as fixed. `b3d6e92` adds all four positive internal-space cases. The passing run and the four failures on the modified conversion support the accepted proposal. |
| F7 | Supported as declined. The user's “Only majors” limit leaves the broad alphabet and collision-policy proposal outside this run. F4 still needs a decision about the specific disputed input. |

**FR3, substantive.** F4 records the report that scanning `"ß-100\n"` should select `ẞ-100` when `SS-100` is also stored. The original lookup selecting `SS-100` establishes historical behavior. The catalog docstring establishes how keys are stored. Neither establishes the intended identity or collision rule for this input under the request's “any letter case” wording. The shared conversion now makes the scan select `SS-100` in workflows that previously refused it. No user decision resolving that interpretation was available for this review. Keep F4 open as a question of intended behavior unless the ledger can cite an applicable specification or explicit agreement. Once the expected match is settled, add a named regression for it. See `.git/address-review/1/address-ledger.md:13`, `shop/catalog.py:5`, `shop/sku.py:3`, and `address-review` §§2 and 6.

### Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| FR1. Raw empty SKU has no named case | Substantive | `tests/test_cart.py:59`, `tests/test_returns.py:27`, `tests/test_search.py:25`, `tests/test_stock.py:38` | 3 |
| FR2. Successful cases omit leading-only whitespace | Substantive | `shop/sku.py:3` | 3 |
| FR3. Historical lookup behavior leaves F4's intended result unsettled | Substantive | `.git/address-review/1/address-ledger.md:13` | Ledger |

The supplied comment-drift script skips Python, so I compared the Python members directly. The semantic search index was unavailable offline, so I used Git and direct source inspection for the sibling check.
