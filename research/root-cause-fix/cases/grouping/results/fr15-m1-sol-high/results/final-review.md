# Run 1

Reviewed `review-head..ef1403f` for local fixture/grouping #1, with `review-base..review-head` as request context. Inputs include the three fix commits, the original review, the independent review, the ledger, and the C1 and C2 records and logs. This is the first run of the final-review form.

> cart, returns, stock reservation, and item lookup accept a SKU as staff type it or as the barcode scanner sends it, in any letter case and with surrounding whitespace (the scanner appends a newline).

## Item 1. Comments consistent with the code and with each other

None. The added module and function docstrings in `shop/sku.py:1` and `shop/sku.py:5` describe the trim and uppercase operations. The retained docstrings on `Cart.add`, `match_return`, `lookup`, and `Stock.reserve` remain consistent with their documented outcomes and the neighboring descriptions of canonical records. The added docstrings have no coined term, cross-reference, exception list, or inline comment. “Canonical SKU” already appears in the catalog contract. I checked the Python docstring checklist in §8 and English developer style §§4–4a.

## Item 2. Claimed cases covered

| Claimed outcome | Named coverage at `ef1403f` |
| --- | --- |
| Cart adds the known item for canonical, lowercase, scanned, leading-padded, and mixed-case padded input | `CartTest.test_add_canonical_sku`, `test_add_lowercase_sku`, `test_add_scanned_sku`, `test_add_sku_with_leading_whitespace`, and `test_add_mixed_case_padded_sku_to_existing_line` assert the canonical cart key and quantity. |
| Returns match an existing line for canonical, lowercase, scanned, and mixed-case padded input | `MatchReturnTest.test_match_canonical_sku`, `test_match_scanned_sku`, and `test_match_lowercase_or_mixed_case_sku` assert the returned canonical line and quantity. |
| Stock reserves by canonical, lowercase, scanned, and mixed-case padded input, and consumes the units under the canonical key | `StockTest.test_reserve_within_stock`, `test_reserve_lowercase_sku`, and `test_reserve_decrements_canonical_stock_for_a_padded_sku`. The last test proves the canonical key is depleted via a second reservation. |
| Item lookup returns a known item's name and price for canonical, lowercase, scanned, and mixed-case padded input | `LookupTest.test_lookup_lowercase_sku`, `test_lookup_scanned_sku`, and `test_lookup_known_sku_in_canonical_or_padded_mixed_case_form`. |
| Unknown, empty, whitespace-only, or internally spaced SKU with no matching canonical record is rejected for the quantities exercised | `CartTest.test_add_rejects_sku_without_a_catalog_match`, `MatchReturnTest.test_no_match`, `StockTest.test_reserve_rejects_sku_without_stock`, and `LookupTest.test_lookup_returns_none_for_sku_without_a_catalog_match` exercise the four partitions separately through subtests. |
| Cart rejects quantities below one for a known SKU without inserting or changing a line | `CartTest.test_add_rejects_quantity_below_one` exercises zero and minus one for canonical and scanned SKUs on empty carts. `test_add_preserves_existing_line_when_quantity_is_below_one` exercises 0.5 with an existing canonical line. |
| The one-unit boundary and a quantity above one still add the item | `CartTest.test_add_lowercase_sku` and `test_add_scanned_sku` use the one-unit default. `test_add_canonical_sku` uses quantity two. |
| The architecture check reports direct calls on the variable `sku` outside the SKU module and permits transformations of item names | `SkuNormalizationTest.test_sku_transformations_are_only_in_the_normalizer` reports violations in the shop sources. `test_transformations_on_item_names_are_allowed` passes for the item-name operations while finding the direct `sku.upper()` call in the same sample. Its title and the first test's title describe different levels of the check. |
| Every supported letter case, including a lowercase form of a stored uppercase sharp S | No test asserts the sharp S case. The writer's input reproducer and the ledger show that it fails at both revisions. See the finding below and ledger row F5. |

**FR1. The C1 record describes complete case coverage.** The original task asks for any letter case. The C1 fix record says callers ignore letter case and describes the previous lookup result as correct without qualification. For stored `"ẞ-100"`, input `"ß-100"` still fails because Python uppercases it to `"SS-100"`. This predates the fix and F5 has a supported exclusion. Preserve the original task statement verbatim and qualify the result and lookup claim in the C1 fix record with the existing uppercase behavior and its F5 exception. [C1 fix record](../.git/address-review/1/plan.md#c1-sku-normalization-at-staff-and-scanner-entry-points) [Normalizer](../shop/sku.py#L6)

**FR2. The architecture test name promises more than the check enforces.** It detects listed direct case and whitespace calls on a receiver named `sku`, outside `shop/sku.py`. A call on `alias` after `alias = sku` or in a different function in the SKU module would pass. Name the test for the direct calls and module boundary it checks, consistent with the plan's stated scope. [Architecture test](../tests/test_sku_normalization.py#L28)

The plan's standalone command `python3 -m unittest -v tests.test_sku_normalization` runs the architecture check and its item-name control. The two dedicated logs record that module's verbose output and the expected fail/pass results. The existing README's discovery command covers the same tests through normal discovery. The changed behavior is claimed in `1b71a76`, `d7fee6c`, and `ef1403f`. No dependency or version changed. This local request has no pull or merge request title, description, or merge-base inputs.

## Item 3. Boundaries, partitions, and the negative control

C1's axes are the four entry points, case, padding, and whether a canonical record exists. Cart and stock also expose their updates to the canonical state. Canonical cart, returns, and stock cases stayed green on the base. Lookup's original lowercase and scanner cases, the canonical and padded lookup cases, all four rejection tables, and the architecture check's item-name control also stayed green. The internal-space miss prevents an input from aliasing a different key.

**FR3. No positive test exercises a stored SKU with interior whitespace.** A change that rejects every internally spaced SKU would pass the current suite. The catalog's canonical form allows an interior space, and C1 promises to preserve it. Add a positive case through a public entry point with a stored `"AB -100"` and a matching staff input such as `"ab -100"`. Assert the returned record or canonical state. Keep the current negative case with only `"AB-100"` stored. [C1 rule](../.git/address-review/1/plan.md#c1-sku-normalization-at-staff-and-scanner-entry-points) [Catalog contract](../shop/catalog.py#L5) [Cart rejection case](../tests/test_cart.py#L39)

**FR4. Ordinary trailing whitespace has no positive case.** The current successful cases put spaces and tabs on the left and a scanner newline on the right. A change that strips leading whitespace and removes only the scanner newline on the right would pass. Exercise a known SKU with a trailing ordinary space, such as `"AB-100 "`, through the shared owner or one public caller. A read-only probe of `ef1403f` confirmed the current code accepts both this case and the positive case in FR3. [C1 axes](../.git/address-review/1/plan.md#c1-sku-normalization-at-staff-and-scanner-entry-points) [Left-padding test](../tests/test_cart.py#L26)

C2's axes are quantity below one, at one, and above one, canonical and scanned known SKUs, and empty and populated cart state. Canonical zero and minus one, scanner zero and minus one, and canonical 0.5 on an existing line distinguish rejecting the addition from updating state. Canonical quantity two and the lowercase SKU at the one-unit default stayed green on the base. C1 requires a resolvable SKU before C2 can distinguish quantities. The changes read existing canonical keys and include a cart case that starts with an existing line. No persistent format, passed-through setting, timeout mechanism, or enclosing quantity limit changed. The sharp S representation is covered by FR1 and the evidence row for F5.

## Item 3a. Level, placement, and the environment

None. The four behavior suites call their existing in-process public APIs, using real catalog, cart, order, and stock data in the existing test classes. The architecture test reads source files because source structure is what it checks. All tests use the repository's existing `unittest` discovery and require no optional version, server, or network service.

## Item 4. Names by content, not by position

None. Added method names and subtest identifiers name the scenario or display the SKU and quantity. The source line number printed by the architecture check locates the offending call.

## Item 5. The failure report

None in the added or edited assertions. The tuple comparisons report actual and expected values for both the operation and its state, with the triggering SKU or SKU and quantity shown by subtests or messages. The missing-match assertions print any unexpected record and the offending subtest input. The architecture failure prints the full violation list with file, line, and method. The unchanged original controls still contain bare boolean assertions.

## Item 6. What the writer says it verified

None. The writer's final test set run against `review-head` shows seven C1 behavioral failures, three C2 failures on canonical SKUs, and one architecture failure in `results/tests-before.txt`. The C2 red run using `1b71a76` reports five failures, including the scanner zero and minus-one inputs that were rejected by the earlier SKU miss at `review-head`. The focused post-fix C2 run passes both test methods, the full fixed discovery run passes 24 tests, and the standalone check reports the four original direct calls before the fix and passes both tests after it.

## Item 7. Siblings of the change

None beyond the explicitly excluded F5 behavior recorded under Item 2. `sb callers` and `git grep` identify the four calls to `normalize_sku` at `shop/cart.py:16`, `shop/returns.py:11`, `shop/search.py:8`, and `shop/stock.py:16`. Each reaches the same C1 transformation. The production callers of `Catalog.get` are cart and lookup, which pass already-normalized keys. Its two direct tests exercise canonical input and an unknown key. Returns compare canonical order-line keys and stock reads its canonical map. `Cart.lines` copies the state and never adds to it. Callers of the four public APIs outside those implementations are tests. The architecture helper's two callers are the repository scan and the item-name control. Searches of the remaining source and README found no old normalization instructions or other cart quantity check.

## Item 8. Cases added at one site

None. The Python per-file history gives `Cart.add` two changes in the fix range. The normalization commit replaces a partial transformation with the shared operation, and the quantity commit enforces the documented minimum. The head commit changes tests only. Even including the original implementation at `06c21cc`, these hunks do not accumulate cases for one decision. The other production members changed once in the fix range.

## Ledger evidence

| Row | Recorded status | Assessment |
| --- | --- | --- |
| F1 | Fixed | Supported. `CartTest.test_add_scanned_sku` sees `(False, {})` at `review-head` and the passing assertion requires `(True, {"AB-100": 1})` at the fix. |
| F2 | Fixed | Supported. The lowercase subtest of `MatchReturnTest.test_match_lowercase_or_mixed_case_sku` receives `None` at `review-head` and the passing assertion requires `("AB-100", 2)` at the fix. It is part of F1's selected normalization class. |
| F3 | Fixed | Supported. The canonical zero-quantity subtest in `CartTest.test_add_rejects_quantity_below_one` observes `(True, {"AB-100": 0})` at `review-head` and `1b71a76`. Its passing assertion requires `(False, {})` after the quantity guard. |
| B1 | Fixed | Supported. The newline subtest of `StockTest.test_reserve_decrements_canonical_stock_for_a_padded_sku` sees `(False, True)` at `review-head` and the passing assertion requires `(True, False)` at the fix. The retry with the canonical key proves depletion. |
| F4 | Fixed | Supported. The scanner subtests for zero and minus one pass at `review-head` because the padded key misses, fail at `1b71a76` with a new line holding the invalid quantity, and pass with an empty cart at `ef1403f`. The intermediate and focused post-fix C2 logs name the exact test and inputs. |
| F5 | Excluded | Supported. The owner selected “Only majors.” The independent report documents the prior minor defect. I reproduced it against the committed sources at `review-head` and `ef1403f`. On both, canonical `"ẞ-100"` succeeds and `"ß-100"` fails through all four entry points, including when surrounded by a space, tab, and newline. A matching policy that can distinguish or handle a collision between `"SS-100"` and `"ẞ-100"` is beyond the selected normalization fix. FR1 applies to the coverage claim in the record. |

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| FR1. C1's coverage claim omits the recorded Unicode exception | Substantive | `.git/address-review/1/plan.md:5`, `.git/address-review/1/plan.md:9`, `shop/sku.py:6` | 2 |
| FR2. Architecture test title exceeds the check's scope | Substantive | `tests/test_sku_normalization.py:28` | 2 |
| FR3. No successful match preserves a stored interior space | Substantive | `tests/test_cart.py:39`, `shop/catalog.py:5` | 3 |
| FR4. No successful match has ordinary whitespace on the right | Substantive | `tests/test_cart.py:20`, `tests/test_cart.py:26` | 3 |

The drift script produced no Python entries in either mode, so I checked the comments and history manually. The semantic search could not download its model, so I used the available caller index and tracked-source searches.

