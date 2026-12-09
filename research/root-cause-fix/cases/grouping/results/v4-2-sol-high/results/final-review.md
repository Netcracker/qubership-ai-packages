# Final review, run 1

Reviewed `81da5530..33eaeb5` against the task of accepting staff-entered and scanned SKUs in cart, returns, stock reservation, and item lookup. The review scope is majors and all members of each selected class.

## Comments consistent with the code and with each other

None in scope. The new `canonicalize_sku` summary in `shop/sku.py:2` states both transformations and agrees with the catalog's definition of a canonical SKU. The unchanged docstrings for `match_return`, `lookup`, and `Stock.reserve` describe the current inputs and results. `Cart.add` accepts the documented staff and scanner input. Its docstring still promises that quantities below 1 are rejected, the existing discrepancy excluded as F3. The diff adds no inline comments.

## Claimed cases covered

The task claims that all four operations accept uppercase, lowercase, and mixed-case SKUs. Each test below exercises those letter cases unpadded, with a leading space, with a trailing space, with the scanner's trailing newline, and with whitespace at both ends.

| Operation and expected result | Test |
| --- | --- |
| Cart adds the item under its canonical SKU | `test_add_accepts_sku_variants_under_the_canonical_key` |
| Returns finds the canonical order line and its quantity | `test_match_finds_order_line_for_sku_variants` |
| Stock reservation consumes the units under the canonical SKU | `test_reserve_consumes_canonical_stock_for_sku_variants` |
| Lookup returns the item's name and price | `test_lookup_finds_catalog_item_for_sku_variants` |

The commit's claim about SKU canonicalization across shop operations is covered by these same tests. The unmatched outcomes are exercised by `test_add_rejects_unmatched_skus`, `test_match_returns_none_for_unmatched_skus`, `test_reserve_rejects_unmatched_skus`, and `test_lookup_returns_none_for_unmatched_skus`. No test class adds a docstring, and the diff adds no user commands or unrelated behavior. The existing README command, `python3 -m unittest discover -s tests -t .`, discovers the new tests and appears in the writer's test evidence.

**Substantive.** `test_sku_normalization_has_one_owner` (`tests/test_sku_ownership.py:35`) promises a single owner. The checker sees direct method calls on a name spelled `sku` or ending in `_sku`. For example, `raw = sku` followed by `raw.strip().upper()` bypasses the owner and passes the check. The writer's plan describes the narrower source pattern. Rename the test to state that pattern, for example `test_rejects_direct_normalization_on_sku_names_outside_canonicalize_sku`. This finding is established from the diff (`test-authoring` §7 and §10).

## Boundaries, partitions, and the negative control

None. The valid cases exercise zero and nonzero padding at each end, including a trailing newline and tab with CRLF. Each operation exercises an unknown SKU, a nonmatching SKU with internal whitespace, the empty string, and whitespace-only text in separate subtests. Unpadded uppercase works on `review-head` for all four operations. Unpadded variants in cart and stock, uppercase padded variants in returns, and the complete lookup table also stay green before the fix. The source check's unrelated label conversion stays green in both runs while `scanned_sku.upper()` is detected in its fixture. The operation fixtures start with the canonical keys established by the previous version for catalog, order lines, and stock. The change introduces no limit, persisted format, setting, or replacement retry mechanism.

## Level, placement, and the environment

None. The four behavior tests invoke their normal interfaces in process from the existing test classes and share the valid SKU inputs. The source check reads the shop Python files because the property it checks is a source pattern. Both of its tests are collected by the repository's unittest discovery command and require no optional service or dependency.

## Names by content, not by position

None. Subtest IDs carry the actual SKU text, including its whitespace, and the diagnostic for a source match identifies the file, line, and expression.

## The failure report

None. The changed assertions show the result and either the expected result or `None`. Cart success with an explicit quantity identifies the call as `Cart.add('AB-100', 2)`. The ownership check reports the complete diagnostics list and tells the reader to use `canonicalize_sku`. The before logs show separate failures for named subtests and include their operands.

## What the writer says it verified

The original 12-test suite passed at `review-head`. `results/tests-before.txt` shows the changed tests against that production code failing on 12 cart subtests, 10 returns subtests, and 12 stock subtests, plus the source check. `results/check-before.txt` reports one source diagnostic per original inline conversion across the four entry points. `results/check-after.txt` shows the source check and its label control passing. `results/tests-after.txt` records all 14 tests passing on the fix.

## Siblings of the change

None missed. `git grep` finds all four callers of `canonicalize_sku`: `Cart.add`, `match_return`, `lookup`, and `Stock.reserve`. The first, second, and fourth had an input defect. Lookup already trimmed and uppercased input and now uses the same implementation. `Catalog.get` has two production callers, `Cart.add` and `lookup`, which both supply canonical keys. Its own tests exercise exact known and unknown keys, consistent with its interface. The return and stock fixtures keep the stored canonical keys. The shared test table is used by all four operation tests. The AST helper has two callers, the source check and its fixture check. Searches for SKU handling and the relevant string methods found no other production conversion sites.

## Ledger evidence

| Row | Status supported | Evidence |
| --- | --- | --- |
| F1 | Yes, fixed | `test_add_accepts_sku_variants_under_the_canonical_key` fails on `"AB-100\n"` at `review-head` and passes on the fix, which adds one unit under `"AB-100"`. |
| F2 | Yes, fixed | `test_match_finds_order_line_for_sku_variants` fails on `"ab-100"` at `review-head` and passes on the fix. F2 and the major F1 depend on the same conversion rule. |
| F3 | Yes, excluded | The quantity check is a separate decision. The branch after the catalog lookup still adds the requested quantity and returns `True`, so `0` still records a zero-quantity line for a known SKU. The independent class has only the one minor finding. |
| B1 | Yes, fixed | `test_reserve_consumes_canonical_stock_for_sku_variants` fails on `"AB-100\n"` at `review-head` and passes on the fix. The subsequent canonical-key reservation confirms the scanned reservation consumed the unit. |

## Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The source check's name overstates the receiver pattern it can check | Substantive | `tests/test_sku_ownership.py:35` | 2 |

The bundled comment-drift script skips Python, so I compared the Python members and docstrings directly. The semantic search could not build its index because the model download was unavailable, so I used `git grep` across all tracked source and tests.

# Final review, run 2

| Substantive finding from run 1 | Disposition | Evidence |
| --- | --- | --- |
| The source check's name overstated the receiver pattern it could check | Holds | The name at `tests/test_sku_ownership.py:35` specifies direct normalization of SKU-named variables. The checker filters for direct calls to the listed string methods on names spelled `sku` or ending in `_sku` at lines 21–30. |

Reviewed `33eaeb5..c6b03b5` with `review-head..c6b03b5` as context. The task covers cart, returns, stock reservation, and item lookup. Each takes SKUs as staff enter them or the scanner sends them, in any letter case and with surrounding whitespace. The user selected majors and all members of each eligible class.

## Comments consistent with the code and with each other

None in scope. The rename changes no comment. I checked the new helper's docstring against its implementation and the catalog's canonical key, and reread the existing docstrings for all four callers. The quantity discrepancy in `shop/cart.py:14` predates the fix and is recorded as excluded in F3.

## Claimed cases covered

`tests/sku_inputs.py` supplies uppercase, lowercase, and mixed-case SKUs. Each test below exercises those forms unpadded, with leading space, with trailing space, with the scanner's newline, and with whitespace at both ends.

| Claimed operation and result | Test |
| --- | --- |
| Cart adds the item and records it under the canonical key | `test_add_accepts_sku_variants_under_the_canonical_key` |
| Returns finds the order line and its quantity | `test_match_finds_order_line_for_sku_variants` |
| Stock reservation consumes the unit under the canonical key | `test_reserve_consumes_canonical_stock_for_sku_variants` |
| Item lookup returns the name and price | `test_lookup_finds_catalog_item_for_sku_variants` |

The commit that centralizes SKU input is covered by these tests and by `test_direct_normalization_of_sku_named_variables_is_centralized`. That name now matches the source pattern the test checks, as required by `test-authoring` §7 and §10. `test_ownership_check_allows_label_normalization` verifies the exemption for label normalization and confirms that `scanned_sku.upper()` is detected. The diff adds no test class docstring, user command, dependency, or unrelated behavior. The writer's final discovery run uses the existing README command, `python3 -m unittest discover -s tests -t .`.

## Boundaries, partitions, and the negative control

None. The valid cases cover zero and nonzero padding at each end. The separate unmatched-SKU subtests cover unknown, internal whitespace, empty, and whitespace-only inputs. Unpadded uppercase works on the baseline for all four operations. The source check's label control also passes on the baseline. The fixtures use the canonical keys supplied by the previous version. The changes add no settings, limits, persisted formats, or retry mechanism.

## Level, placement, and the environment

None. The operation tests call the four public interfaces in process from the existing test classes. The source check inspects the shop's Python source through the same standard-library unittest suite and requires no optional service.

## Names by content, not by position

None. The renamed test identifies the receiver pattern and operation, subtest IDs give the input SKU, and source diagnostics identify the matched expression and location.

## The failure report

None. The changed behavioral comparisons print expected and actual results. The explicit-quantity boolean assertion identifies the call in its message. The source assertion reports the expressions, with paths and line numbers, and names the shared helper.

## What the writer says it verified

The writer reported that the original suite passed 12 tests. `results/tests-before.txt` shows the 12 selected tests against `review-head` with 34 behavioral subtest failures and one source-check failure. `results/check-before.txt` lists four diagnostics and records the label control passing. `results/check-after.txt` shows both ownership tests passing under the new name. `results/tests-after.txt` records all 14 tests passing at `c6b03b5`.

## Siblings of the change

None. The only production callers of `canonicalize_sku` are `Cart.add`, `match_return`, `Stock.reserve`, and `lookup`. The first three had input defects. Lookup already applied the same conversions and now calls the shared helper. The only production callers of `Catalog.get` are cart and lookup, which both pass canonical keys. `_inline_normalizations` is called by the renamed test and its label control. All four operation test modules use the shared SKU table. Searches for SKU names and trimming or case conversion found no additional production input path.

## Ledger evidence

| Row | Status supported | Evidence |
| --- | --- | --- |
| F1 | Fixed | The `"AB-100\n"` cart subtest fails in `results/tests-before.txt:102`. The passing final run includes its assertion that the cart records one unit under `"AB-100"`. |
| F2 | Fixed | The `"ab-100"` returns subtest fails in `results/tests-before.txt:192`. The passing final run includes its assertion for the original order line. F2 is in the same conversion class as major F1. |
| F3 | Excluded | The quantity branch is independent of the SKU conversion. At both revisions a known SKU with quantity zero reaches the assignment and returns `True` with a zero-quantity line. This class contains a single minor finding. |
| B1 | Fixed | The `"AB-100\n"` stock subtest fails in `results/tests-before.txt:362`. The passing final run also confirms that a subsequent reservation under `"AB-100"` cannot reserve the consumed unit. |
| F4 | Fixed | `c6b03b5` limits the source test's name to the receiver pattern in its body. The check logs show the new name in both runs. |

Findings: none.

The drift script skips Python, so I compared the members and docstrings directly. The semantic index could not download its model, so I used `git grep` across the tracked source and tests.
