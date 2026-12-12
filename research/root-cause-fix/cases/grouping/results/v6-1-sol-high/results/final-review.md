## Run 1

Reviewed `review-head..152545d1f9b7b3c55f0f4f3c843b2e1f31a81cf4` against the staff-entered and scanned SKU request, the nine commit messages, and the review ledger. This is the first final-review report for the range.

### 1. Comments consistent with the code and with each other

**Substantive — Ambiguous input can fail with stock available.** `Stock.reserve` says “Returns False when fewer units are in stock.” With two units each of `ẞ-100` and `SS-100`, a reservation for one unit using `ß-100` returns `False` and leaves both levels unchanged. `Cart.add` likewise lists an unknown SKU as a reason to decline, but also declines an input that matches multiple existing keys. State in both docstrings that an ambiguous SKU declines the operation. The separate cart quantity discrepancy is the excluded F3. This checks the return contract in pythondoc-authoring §4 and §8. See [stock.py:14](../shop/stock.py#L14) and [cart.py:14](../shop/cart.py#L14).

**Substantive — The catalog helper leaves the Unicode boundary implicit.** “A custom get method can expose keys independently of the stored entries. Such catalogs receive a trimmed uppercase key through get.” This leaves a caller with an enumerable backend using a standard accessor, such as `OrderedDict`, without a way to tell which matching behavior applies. Document which catalog sources participate in case-fold matching and what happens when a key cannot be matched uniquely. Apply the same rule to the enumerable sibling in item 7. See pythondoc-authoring §4 and §8 and [catalog.py:20](../shop/catalog.py#L20).

The drift script produced no member inventory for the Python files, so I read the two added docstrings and the unchanged docstrings on `Cart.add`, `match_return`, `lookup`, and `Stock.reserve` against their bodies and neighboring comments. The returns and lookup docstrings allow the absent result. The matcher states whitespace handling, case precedence, duplicate handling, and the default. The comments use established terms, and the diff adds no inline comments. I found no other actionable wording issues under english-developer-style §4 or §4a.

### 2. Claimed cases covered

| Claim | Named test and exercised case |
| --- | --- |
| Cart accepts typed and scanned SKUs and stores the canonical key | `test_add_uses_the_canonical_sku_as_the_cart_key` |
| Returns find the matching order line for typed and scanned SKUs | `test_match_return_uses_the_canonical_order_key` |
| Stock accepts typed and scanned SKUs and debits the canonical key | `test_reserve_debits_the_canonical_stock_key` |
| Lookup finds the catalog item for typed and scanned SKUs | `test_lookup_uses_the_canonical_catalog_key` |
| Exact Unicode keys win, a unique case fold matches, ambiguous variants fail, and the uppercase fallback handles dotless I and the combined variant | `test_add_requires_an_exact_or_unambiguous_unicode_sku`, `test_match_return_requires_an_exact_or_unambiguous_unicode_sku`, `test_reserve_requires_an_exact_or_unambiguous_unicode_sku`, and `test_lookup_requires_an_exact_or_unambiguous_unicode_sku`. The table has exact keys in the presence of a second candidate, unique and colliding sharp S keys, typed and scanned dotless I, and typed and scanned combined variants with their collision case. |
| A repeated SKU returns the first order line | `test_match_return_uses_the_first_line_for_a_repeated_sku` exercises an exact key, a case-fold match, and the uppercase fallback. |
| Return lines come from iteration, including mappings and mapping iterators of order-line pairs | `test_match_return_reads_order_lines_by_iteration` exercises a plain dictionary and a mapping that is its own iterator. |
| Existing catalog clients use `get`, including external storage and overridden visibility | `test_cart_and_lookup_accept_catalogs_with_get` exercises a dictionary, a get-only object, and a subclass with external storage. `test_cart_and_lookup_respect_catalog_get_overrides` exercises a hidden item. `test_cart_and_lookup_find_virtual_catalog_items` exercises a virtual visible SKU when a hidden stored key shares its case fold. |
| The source check catches direct case and trim calls on `sku` outside the shared matcher | `test_shop_uses_shared_sku_matcher` reported all four previous entry points on the base. `test_non_sku_string_operations_are_allowed` exercises an unrelated label. |

**Substantive — The source test name claims more than the check observes.** `test_shop_uses_shared_sku_matcher` detects a listed transform with the literal receiver name `sku`. It would pass after a local alias or after removing the shared call entirely. Rename the test to state what the existing, deliberately scoped check detects. This keeps the declined alias-tracking proposal out of scope. See test-authoring §5 and §7 and [test_sku_normalization.py:26](../tests/test_sku_normalization.py#L26).

The shared table crosses uppercase, lowercase, and mixed case with unpadded input, leading space and tab, scanner newline, and both kinds of padding. The changes add no test class comment, dependency, version, or documented command. The existing README command is the same discovery command in the writer’s green run, which used verbose output. The unsupported catalog cases are in item 7 and the ledger review. See [sku_inputs.py](../tests/sku_inputs.py) and [README.md:3](../README.md#L3).

### 3. Boundaries, partitions, and the negative control

**None beyond the catalog coverage gap in item 7.** The shared table separates missing, empty, whitespace-only, and interior-whitespace SKUs. It tests outer Unicode whitespace, unique candidates, and the transition to two distinct candidates. Exact keys amid a collision and repeated identical order keys distinguish ambiguity from repeated entries. Exact ASCII lookups and the existing already-supported scanner or lowercase cases remain green at the base, as does the source check’s unrelated label control. The tests pass the pre-existing canonical representations directly as cart catalog entries, stock levels, and order lines. No persisted format, setting, wait mechanism, or limit changed. The positive interior-space case is recorded under F5. See test-authoring §4 and [sku_inputs.py](../tests/sku_inputs.py).

### 3a. Level, placement, and the environment

**None.** Cart, returns, stock, and lookup are exercised in process through their normal entry points beside the existing tests. The catalog-client module shares adapter fixtures across its two callers. The source check reads the checked-out source by design and needs no optional service or setting. The repository’s discovery command covers six behavior-test modules and the source check. See test-authoring §3 and §9 and [tests-after.txt](tests-after.txt).

### 4. Names by content, not by position

**None.** Subtests name the input SKU, stored keys, client, or source type. “First line” in the repeated-SKU test specifies the ordering guarantee for equal keys. See [test_returns.py:49](../tests/test_returns.py#L49).

### 5. The failure report

**None.** The added equality, identity, and absence assertions report the compared values. Stock assertion messages identify which reservation failed, and the source check lists every offending path and line. The before logs show the SKU and key set for a Unicode failure and both operands for the repeated return line. See test-authoring §7 and [round-3-tests-before.txt:79](../.git/address-review/1/round-3-tests-before.txt#L79).

### 6. What the writer says it verified

The writer’s run over `review-head` with the final tests overlaid records 25 test methods and 64 failures, including 63 behavior subtest failures and one source-check failure. The source-only red run identifies cart, returns, search, and stock and leaves the label control green. At `152545d` the writer reports all 27 tests passing, including both source-check tests. The intermediate runs isolate regressions introduced inside the range. See [tests-before.txt](tests-before.txt), [tests-after.txt](tests-after.txt), [check-before.txt](check-before.txt), and [check-after.txt](check-after.txt).

### 7. Siblings of the change

`find_sku` has three production callers. `match_return` supplies order-line pairs, `Stock.reserve` supplies stock levels, and `find_catalog_item` supplies catalog keys or an uppercase probe. `find_catalog_item` has two callers, `Cart.add` and `lookup`. The exact-key `Catalog.get` API takes a canonical key and has no separate typed or scanned entry point. The constructors and cart-line reader consume or expose canonical keys. The source helper `sku_normalization_lines` has the source check and unrelated-label control as its two callers. The tracked Python and README search found no additional staff-input handler or list of handlers to update. See [sku.py:4](../shop/sku.py#L4), [catalog.py:19](../shop/catalog.py#L19), and [test_sku_normalization.py:11](../tests/test_sku_normalization.py#L11).

**Substantive — An enumerable catalog skips case-fold matching.** `find_catalog_item` only supplies keys for an exact `dict` type, `Mapping.get`, or the base `Catalog.get`. At `152545d`, an `OrderedDict` containing only `ẞ-100` returns `None` from lookup and `False` from cart for the scan `" \tß-100\n"`. The same item in a regular dictionary or standard catalog succeeds through both clients. `OrderedDict` exposes its stored keys through the standard mapping interface. Apply the shared key selection rule to its visible keys and cover the unique and ambiguous cases through both clients. Preserve the existing filtering and virtual-key tests for custom accessors. See [catalog.py:29](../shop/catalog.py#L29) and [test_catalog_clients.py:33](../tests/test_catalog_clients.py#L33).

### Ledger evidence

| Row | Does the evidence support the status? |
| --- | --- |
| F1 | Yes, fixed. The final base log shows the cart scanner failure for `AB-100\n`. The green test also verifies the stored key. [tests-before.txt:116](tests-before.txt#L116) |
| F2 | Yes, fixed. The final base log shows the lower-case `ab-100` return miss. The green test verifies the returned order line. [tests-before.txt:228](tests-before.txt#L228) |
| F3 | Yes, excluded. The current body still increments the line by a zero quantity and returns `True`. The recorded major-only limit excludes this separate class. [cart.py:20](../shop/cart.py#L20) |
| B1 | Yes, fixed. The final base log shows the failed scan reservation. The green test verifies both success and debit with the canonical-key reservation. [tests-before.txt:396](tests-before.txt#L396) |
| F4 | Yes, fixed for the reported sharp S cases. All four entry points show the miss and incorrect selections at `1de626a`, and the final green suite verifies unique, exact, and ambiguous cases with available keys. The catalog scope gap is in item 7 and F14. [unicode-tests-before.txt](../.git/address-review/1/unicode-tests-before.txt) |
| F5 | Yes, declined. The earlier reviewer verified that a stored SKU with an internal space remains reachable. The shared table protects against collapsing an internal space into a different key. [independent-review.md:25](independent-review.md#L25) |
| F6 | Yes, declined. The recorded source check covers direct receivers and catches all four known former conversions. No remaining production path uses an alias to convert typed or scanned input outside the matcher. [check-before.txt](check-before.txt) |
| F7 | Yes, fixed. Both dotless-I rows fail in all four entry points at `ce023c1`. The same rows pass at the reviewed head. [compat-tests-before.txt:71](../.git/address-review/1/compat-tests-before.txt#L71) |
| F8 | Yes, fixed for the reported get interface and filtering. The prior run records errors for dictionary and get-only callers and failed filtering assertions in both clients. The final run passes those tests. [compat-tests-before.txt:31](../.git/address-review/1/compat-tests-before.txt#L31) |
| F9 | Yes, fixed. The original mapping-as-pairs case raised at `ce023c1`. The final test includes that dictionary and passes. [compat-tests-before.txt:19](../.git/address-review/1/compat-tests-before.txt#L19) |
| B2 | Yes, fixed. Both external-storage subclass cases raised at `260cb71` and pass in the final run. [external-catalog-before.txt](../.git/address-review/1/external-catalog-before.txt) |
| F10 | Yes, fixed. The round-three log shows quantity 3 returned for the repeated key whose first line carries quantity 2. The final test passes. [round-3-tests-before.txt:79](../.git/address-review/1/round-3-tests-before.txt#L79) |
| F11 | Yes, fixed. The mapping iterator raised at `bc11be3` and returns the expected order line at the reviewed head. [round-3-tests-before.txt:19](../.git/address-review/1/round-3-tests-before.txt#L19) |
| F12 | Yes, fixed. Both virtual-item cases fail at `bc11be3` and pass in the final test run. [round-3-tests-before.txt:146](../.git/address-review/1/round-3-tests-before.txt#L146) |
| F13 | Yes, fixed for the reported combined variant. All four callers miss the unique combined key at `bc11be3`. The final tests accept the unique case and reject the collision. [round-3-tests-before.txt:31](../.git/address-review/1/round-3-tests-before.txt#L31) |
| F14 | **No, substantive.** The evidence explains what the canonical-key `get` interface exposes. It confirms the wrong result and gives no agreement limiting the any-case requirement to particular catalog backends. `ß-100` still misses a lone `ẞ-100` key in the reported adapter. Record an explicit scope decision for get-only catalogs or resolve the matching gap and add Unicode cases for both clients. See address-review §2 and §6. [address-ledger.md:26](../.git/address-review/1/address-ledger.md#L26) |
| F15 | Yes, declined as a proposal. The major-only selection and the existing `get` contract support declining this particular interface change. F14 is about the observed behavior. [address-ledger.md:27](../.git/address-review/1/address-ledger.md#L27) |

### Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Cart and stock docs omit ambiguous input | Substantive | `shop/cart.py:14`, `shop/stock.py:14` | 1 |
| Catalog helper docs leave the Unicode matching boundary implicit | Substantive | `shop/catalog.py:20` | 1 |
| Source-check name claims behavior its assertions cannot prove | Substantive | `tests/test_sku_normalization.py:26` | 2 |
| An enumerable catalog skips case-fold matching | Substantive | `shop/catalog.py:29` | 7 |
| F14 evidence does not support the disputed status | Substantive | `.git/address-review/1/address-ledger.md:26` | Ledger evidence |

The drift script supplied no Python entries, so I checked the comments manually. The semantic search could not download its index model in this environment. Its caller queries worked, and I used tracked-source searches for additional paths.



## Run 2

Reviewed `152545d..e7ccf34fb8e0b8acdb7f09600bbd8a1e12ffc124` with `review-head..e7ccf34` as context. The task covers letter case and surrounding whitespace for typed and scanned SKUs in cart, returns, stock reservation, and lookup.

| Run 1 finding | Status at `e7ccf34` | Evidence |
| --- | --- | --- |
| Cart and stock docs omit ambiguous input | Holds for the reported cases | Both docstrings name ambiguity, and the Unicode collision tests assert each operation declines. See item 1 for the catalog scope. [Cart.add](../shop/cart.py#L14) and [Stock.reserve](../shop/stock.py#L14) |
| Catalog helper docs leave the Unicode matching boundary implicit | Reshaped | The docstring states the ambiguity outcome and uppercase fallback. “Standard get methods” still describes the wrong boundary for `ChainMap` and proxies that delegate to custom methods. See item 1. [find_catalog_item at e7ccf34](../shop/catalog.py#L20) |
| Source-check name claims behavior its assertions cannot prove | Partly | The rename names the receiver. It still refers to all direct calls and implies a call to the matcher. See item 2. [Source check](../tests/test_sku_normalization.py#L26) |
| An enumerable catalog skips case-fold matching | Reshaped | Ordinary `OrderedDict` and `MappingProxyType` inputs pass the new cases. `ChainMap` still takes the uppercase probe. See item 7. [Mapping cases](../tests/test_catalog_clients.py#L63) |
| F14 evidence does not support the disputed status | Holds as an open status | The ledger records the observed get-only limitation and the pending decision. See ledger evidence. [F14](../.git/address-review/1/address-ledger.md#L26) |

### 1. Comments consistent with the code and with each other

**Substantive.** The `find_catalog_item` docstring says, “The standard Catalog and mappings with standard get methods can match against their stored keys.” A caller reading “standard” as the method provided by the standard-library mapping would expect stored-key matching for `ChainMap`. It takes the uppercase fallback. A mapping proxy enters the stored-key branch even when its `get` delegates to a custom implementation. State the supported contract after resolving both cases in item 7. Carry its ambiguity scope into `Cart.add` if the custom catalog path remains subject to F14. See pythondoc-authoring §4 and §8, english-developer-style §4, and `shop/catalog.py:23–26` at `e7ccf34`.

The revised stock and cart docstrings name the correct outcome for the reported collision. The quantity clause was already present and is the excluded F3. The return and lookup docstrings allow their absent result. The shared matcher documents whitespace, precedence, the first repeated entry, and the default. I checked the neighboring class and method docstrings and the entire diff for inline comments. The change adds no inline comments or new terms without a source. [Stock.reserve](../shop/stock.py#L11), [Cart.add](../shop/cart.py#L11), [match_return](../shop/returns.py#L6), [lookup](../shop/search.py#L6), and [find_sku](../shop/sku.py#L4)

### 2. Claimed cases covered

| Claim | Named test and exercised case |
| --- | --- |
| Cart accepts typed and scanned SKUs and adds under the canonical key | `test_add_uses_the_canonical_sku_as_the_cart_key` |
| Returns match typed and scanned SKUs to order lines | `test_match_return_uses_the_canonical_order_key` |
| Stock accepts typed and scanned SKUs and debits the canonical key | `test_reserve_debits_the_canonical_stock_key` |
| Lookup retrieves items by typed and scanned SKUs | `test_lookup_uses_the_canonical_catalog_key` |
| Unicode exact keys take precedence, a unique case-fold match succeeds, and ambiguous variants fail | `test_add_requires_an_exact_or_unambiguous_unicode_sku`, `test_match_return_requires_an_exact_or_unambiguous_unicode_sku`, `test_reserve_requires_an_exact_or_unambiguous_unicode_sku`, and `test_lookup_requires_an_exact_or_unambiguous_unicode_sku`. They exercise sharp S, exact keys amid a collision, the dotless-I fallback, combined variants, and their collision. |
| Returns preserve the first repeated order line and read sources by iteration | `test_match_return_uses_the_first_line_for_a_repeated_sku` covers exact, case-folded, and fallback matches. `test_match_return_reads_order_lines_by_iteration` covers a dictionary of line pairs and a mapping that is its own iterator. |
| Catalog clients accept `get` adapters and honor filtering and virtual keys | `test_cart_and_lookup_accept_catalogs_with_get`, `test_cart_and_lookup_respect_catalog_get_overrides`, and `test_cart_and_lookup_find_virtual_catalog_items` cover a dictionary, get-only and external storage, and unwrapped overrides. Item 7 records the missing delegated-override case. |
| Standard mapping accessors support Unicode matching and reject ambiguity | `test_cart_and_lookup_match_unicode_in_standard_mappings` covers `OrderedDict` and `MappingProxyType` over ordinary dictionaries through both clients. Item 7 records the missing `ChainMap` case. |
| The source check catches direct case and trim calls on `sku` outside `find_sku` | `test_direct_calls_on_sku_use_the_shared_matcher` reports the four old call sites on the base. `test_non_sku_string_operations_are_allowed` exercises an unrelated label. |

**Substantive.** `test_direct_calls_on_sku_use_the_shared_matcher` would accept a direct `sku.startswith(...)` call. It also accepts source that makes no call to the matcher. Name the tested scope, for example `test_sku_case_and_trim_calls_are_confined_to_the_matcher`. The check can retain its current scope. See test-authoring §5 and §7. [Source predicates](../tests/test_sku_normalization.py#L8) and [test name](../tests/test_sku_normalization.py#L26)

The shared input table covers uppercase, lowercase, and mixed case with no padding, leading spaces and tabs, a trailing scanner newline, and both leading and trailing whitespace. The diff adds no test class comments, documented commands, version changes, or dependencies. The mapping classification change also reaches proxies over custom storage, as described in item 7. [SKU inputs](../tests/sku_inputs.py) and [README test command](../README.md#L3)

### 3. Boundaries, partitions, and the negative control

**None beyond item 7 and F14.** Cases cover empty and whitespace-only input, missing keys, interior whitespace, and outer Unicode whitespace. The one-key and two-key cases isolate ambiguity, and exact input amid collisions protects direct key selection. Repeated identical keys exercise the distinct-key boundary. Existing canonical ASCII, lowercase search and stock, scanned returns and search, plain dictionary, and unwrapped custom-accessor cases pass at the base. The source check's label control also passes there. Stores are initialized with the pre-existing canonical-key representation. See test-authoring §4. [SKU inputs](../tests/sku_inputs.py), [mapping tests](../tests/test_catalog_clients.py), and [base source check](check-before.txt)

### 3a. Level, placement, and the environment

**None.** The behavior tests call the normal entry points in process. The new mapping cases sit with the existing cross-client catalog adapter tests. The source check reads the checkout by design. Both suites run through unittest without optional services or settings. See test-authoring §3 and §9. [Green suite](tests-after.txt)

### 4. Names by content, not by position

**None.** Subtests identify the client, SKU, stored keys, or source type. “First line” in the return test states the ordering guarantee for repeated keys. [Return tests](../tests/test_returns.py#L49) and [mapping cases](../tests/test_catalog_clients.py#L63)

### 5. The failure report

**None.** The mapping rows report the client, backend type, stored keys, submitted SKU, and both operands. Each client and catalog case gets its own subtest. The source check compares the complete list of violations. See test-authoring §7. [Mapping red run](../.git/address-review/1/mapping-tests-before.txt) and [source check red run](check-before.txt)

### 6. What the writer says it verified

The writer's final tests overlaid on `review-head` ran 26 methods with 70 failures. The source check accounted for one and reported all four former direct conversions. Its unrelated label control passed. At `e7ccf34`, all 28 tests passed, including both source tests. The mapping red run on `152545d` records eight independent subtest failures for the two clients, two backend types, and the unique and ambiguous inputs. The other catalog-client tests passed in that run. I used the writer's red and green runs for this item. [Base suite](tests-before.txt), [green suite](tests-after.txt), [source check on the base](check-before.txt), [source check at the reviewed head](check-after.txt), and [mapping red run](../.git/address-review/1/mapping-tests-before.txt)

### 7. Siblings of the change

The caller search found three calls to `find_sku` from catalog, returns, and stock. Returns supplies order-line pairs and stock supplies SKU-keyed levels. Both catalog clients, `Cart.add` and `lookup`, use `find_catalog_item` and share the two findings below. The canonical-only `Catalog.get` consumes an already selected key. The constructors and cart-line reader work with canonical keys. The source helper has two callers, the repository scan and the unrelated-label control. I read every tracked production path for staff-entered SKUs and found those same four entry points. [Shared matcher](../shop/sku.py#L4) and [source helper](../tests/test_sku_normalization.py#L11)

**Substantive.** `collections.ChainMap` exposes its keys and supplies a standard library `get` implemented in Python. The check at `shop/catalog.py:31–33` sends it through the uppercase fallback. I reproduced both outcomes at `e7ccf34` with the scan `" \tß-100\n"`. A sole `ẞ-100` yields `None` from lookup and `False` from cart. With both `ẞ-100` and `SS-100`, lookup returns the `SS-100` item and cart adds it. An ordinary `OrderedDict` gives the intended result in both cases. Apply the matching rule to `ChainMap`'s public keys and add the two cases to the shared catalog-client test.

**Substantive.** `MappingProxyType` can delegate its built-in `get` to a custom accessor. Wrap a dictionary that advertises `ẞ-100` as a backing key and whose `get` exposes only the virtual `SS-100`. At `152545d`, cart adds `SS-100` and lookup returns the exposed item for that exact input. At `e7ccf34`, both miss because candidate selection chooses the hidden `ẞ-100` and its `get` returns `None`. The unwrapped custom accessor still works. Preserve the wrapped catalog's visible `get` result and cover the proxy and unwrapped control through both clients. See `shop/catalog.py:31–42` at the reviewed head and test-authoring §4.

### Ledger evidence

| Row | Status supported at the reviewed head |
| --- | --- |
| F1 | Fixed. The base fails on `AB-100\n`, and the green cart test checks the canonical key. [Base cart failure](tests-before.txt#L116) |
| F2 | Fixed. The base misses `ab-100`, and the green return test asserts the order line. [Base return failure](tests-before.txt#L228) |
| F3 | Excluded. The quantity clause was present at the base, and the separate minimum-quantity property was excluded by the major-only scope. [Ledger](../.git/address-review/1/address-ledger.md#L13) |
| B1 | Fixed. The base fails on the scan, and the green stock test verifies the debit against the canonical key. [Base stock failure](tests-before.txt#L396) |
| F4 | Fixed for the reported sharp S cases. The initial Unicode red run shows unique misses and wrong collision choices. All four reported client cases pass at the reviewed head. [Unicode red run](../.git/address-review/1/unicode-tests-before.txt) |
| F5 | Declined. The earlier reviewer confirmed that a valid internal-space SKU is reachable. The shared boundary case guards against collapsing an internal space. [Independent review](independent-review.md#L25) |
| F6 | Declined. The four known direct conversions are detected. The sibling search found no production conversion through a local alias. [Source check red run](check-before.txt) |
| F7 | Fixed. Both dotless-I forms fail at `ce023c1` and pass in the final suite. [Compatibility red run](../.git/address-review/1/compat-tests-before.txt#L71) |
| F8 | Fixed for the reported dictionary, get-only, and direct filtering cases. The broader preservation of custom visibility remains incomplete for a delegated accessor, as described in item 7. [Compatibility red run](../.git/address-review/1/compat-tests-before.txt#L31) |
| F9 | Fixed. The original mapping-as-pairs case raised at `ce023c1` and returns the order line in the final suite. [Compatibility red run](../.git/address-review/1/compat-tests-before.txt#L19) |
| B2 | Fixed. Both external-storage subclass cases raised at `260cb71` and pass in the final suite. [External storage red run](../.git/address-review/1/external-catalog-before.txt) |
| F10 | Fixed. The repeated fallback key returned the line whose quantity was 3. The final test verifies quantity 2 as the first match. [Round 3 red run](../.git/address-review/1/round-3-tests-before.txt#L79) |
| F11 | Fixed. The mapping iterator raised at `bc11be3` and returns the line in the final suite. [Round 3 red run](../.git/address-review/1/round-3-tests-before.txt#L19) |
| F12 | Fixed for the original unwrapped adapter. The proxy regression in item 7 leaves the same property open for delegated accessors. [Round 3 red run](../.git/address-review/1/round-3-tests-before.txt#L146) |
| F13 | Fixed. Both forms of the combined Unicode input miss at `bc11be3`. The final tests also reject the collision. [Round 3 red run](../.git/address-review/1/round-3-tests-before.txt#L31) |
| F14 | **Open.** The get-only limitation is reproducible. The ledger records the pending decision on keeping the uppercase probe or extending the adapter contract. [Ledger](../.git/address-review/1/address-ledger.md#L26) |
| F15 | Declined as the earlier interface proposal. The reopened scope decision is recorded under F14. [Ledger](../.git/address-review/1/address-ledger.md#L27) |
| F16 | **Partly supported.** The eight red and green subtests cover the named ordinary `OrderedDict` and `MappingProxyType` cases. The broad enumerable-mapping claim fails for `ChainMap` in item 7. [Mapping red run](../.git/address-review/1/mapping-tests-before.txt) |
| F17 | Fixed for the reported collisions. Both docstrings name ambiguity and the tests verify `False`. Item 1 records the unresolved catalog scope. [Cart.add](../shop/cart.py#L14) and [Stock.reserve](../shop/stock.py#L14) |
| F18 | **Partly supported.** The rename mentions direct calls and the guard is green. Item 2 explains the scope the name still overstates. [Source check](../tests/test_sku_normalization.py#L26) |
| F19 | **Partly supported.** The updated docstring names the two matching paths and the ambiguity outcome. Its criterion for deciding which path applies remains misleading, as item 1 describes. [Ledger](../.git/address-review/1/address-ledger.md#L31) |
| F20 | **Open at the reviewed head.** The `ChainMap` result in item 7 reproduces it. The ledger records a subsequent fix outside this run's range. [ChainMap red run](../.git/address-review/1/chainmap-tests-before.txt) |
| F21 | **Open at the reviewed head.** The proxy result in item 7 reproduces it. [Virtual mapping red run](../.git/address-review/1/virtual-mapping-tests-before.txt) |

### Findings index

| Finding | Label | File and line at `e7ccf34` | Item |
| --- | --- | --- | --- |
| The catalog docstring leaves callers with the wrong classification of mapping accessors | Substantive | `shop/catalog.py:23` | 1 |
| The source-check name still overstates the operations it checks | Substantive | `tests/test_sku_normalization.py:26` | 2 |
| `ChainMap` skips matching against its public SKU keys | Substantive | `shop/catalog.py:31` | 7 |
| A mapping proxy masks a custom accessor's visible SKU | Substantive | `shop/catalog.py:31` | 7 |

The drift script emitted no Python members for either range, so I inspected the docstrings and inline comments manually. Semantic search could not download its model in this environment. The caller queries worked, and I used tracked-source search for other paths.

## Run 3

Reviewed `e7ccf34..fa313445916fc0fb79a44bd2436d6a9bf0e78927` with `review-head..fa31344` as context. The task covers letter case and surrounding whitespace for typed and scanned SKUs in cart, returns, stock reservation, and item lookup.

| Run 2 finding | Status at `fa31344` | Evidence |
| --- | --- | --- |
| The catalog docstring gives the wrong criterion for mapping accessors | Holds | The helper uses mapping keys regardless of the implementation of `get`. The docstring identifies mappings and users of `Catalog.get` as key sources. Item 7 covers an issue with how those keys are read. [Catalog helper](../shop/catalog.py#L19) |
| The source-check name overstates the operations it checks | Holds | The name specifies direct case and trim calls on `sku` and states where they are allowed. [Source check](../tests/test_sku_normalization.py#L26) |
| `ChainMap` skips matching against its public SKU keys | Holds for the reported cases | Both clients match the unique Unicode key and reject the collision. Item 7 covers a separate regression with layered mappings. [Mapping cases](../tests/test_catalog_clients.py#L70) |
| A mapping proxy masks a custom accessor's visible SKU | Holds | Both clients find the virtual key for exact and lowercase input while disregarding the hidden key when testing for ambiguity. [Virtual mapping cases](../tests/test_catalog_clients.py#L59) |

### 1. Comments consistent with the code and with each other

**None beyond item 7 and the pending F14 decision.** I checked both changed docstrings and the neighboring catalog, cart, returns, stock, and lookup docstrings. The catalog helper states its key sources and the ambiguity outcome. The matcher states the order of matches and that `None` from `read` marks a key unavailable. Item 7 records where enumerating a mapping contradicts the intended use of the accessor. There are no added inline comments or terms without a source. See pythondoc-authoring §4 and §8 and english-developer-style §4a. [Catalog helper](../shop/catalog.py#L19) and [shared matcher](../shop/sku.py#L4)

### 2. Claimed cases covered

| Claim | Named test and exercised case |
| --- | --- |
| Cart accepts typed and scanned SKUs and adds under the canonical key | `test_add_uses_the_canonical_sku_as_the_cart_key` |
| Returns match typed and scanned SKUs to order lines | `test_match_return_uses_the_canonical_order_key` |
| Stock accepts typed and scanned SKUs and debits the canonical key | `test_reserve_debits_the_canonical_stock_key` |
| Lookup retrieves items by typed and scanned SKUs | `test_lookup_uses_the_canonical_catalog_key` |
| Unicode exact keys take precedence, unique case variants match, and ambiguous variants fail | `test_add_requires_an_exact_or_unambiguous_unicode_sku`, `test_match_return_requires_an_exact_or_unambiguous_unicode_sku`, `test_reserve_requires_an_exact_or_unambiguous_unicode_sku`, and `test_lookup_requires_an_exact_or_unambiguous_unicode_sku`. Shared cases cover sharp S, exact keys amid a collision, dotless I, combined variants, and their collision. |
| Returns preserve the first repeated line and read order sources by iteration | `test_match_return_uses_the_first_line_for_a_repeated_sku` covers exact, case-folded, and fallback matches. `test_match_return_reads_order_lines_by_iteration` covers both iterable mapping forms. |
| Catalog clients keep get-only and external-storage backends working and honor filtered items | `test_cart_and_lookup_accept_catalogs_with_get` and `test_cart_and_lookup_respect_catalog_get_overrides`. General Unicode matching for get-only backends is pending under F14. |
| Mapping catalogs use public keys for Unicode matching | `test_cart_and_lookup_match_unicode_in_standard_mappings` exercises `OrderedDict`, `MappingProxyType`, and `ChainMap` for a unique key and a collision. The layered-mapping case is recorded in item 7. |
| Mapping wrappers preserve virtual items and exclude items hidden by `get` | `test_cart_and_lookup_find_virtual_catalog_items` exercises exact and lowercase input through a proxy over a custom dictionary. An unwrapped `Catalog` override exercises the same visible and hidden keys. |
| Direct case and trim calls on `sku` are confined to the shared matcher | `test_direct_case_and_trim_calls_on_sku_are_confined_to_the_matcher` detects the four former sites. `test_non_sku_string_operations_are_allowed` covers unrelated label operations. |

The shared table crosses upper, lower, and mixed case with no padding, leading spaces and tabs, a trailing scanner newline, and both leading and trailing whitespace. The delta changes no test class comments, documented commands, versions, or dependencies. [SKU inputs](../tests/sku_inputs.py) and [source check](../tests/test_sku_normalization.py#L26)

### 3. Boundaries, partitions, and the negative control

**None beyond item 7 and F14.** Existing cases exercise missing keys, empty and whitespace-only input, interior whitespace, outer Unicode whitespace, repeated entries, and exact input amid a collision. The ChainMap cases distinguish one matching key from two and keep `OrderedDict` and ordinary proxies as controls. The proxy regression uses an unwrapped `Catalog` override as its control and exercises exact and lowercase input. Catalogs and stock start with existing canonical keys. Exact uppercase input stays green in the layered-mapping and shelf probes in item 7. See test-authoring §4. [SKU inputs](../tests/sku_inputs.py), [catalog cases](../tests/test_catalog_clients.py#L59), [ChainMap red run](../.git/address-review/1/chainmap-tests-before.txt), and [proxy red run](../.git/address-review/1/virtual-mapping-tests-before.txt)

### 3a. Level, placement, and the environment

**None.** The changed tests sit beside the existing in-process catalog-client and source-check cases. They use the ordinary unittest entry point and require no optional services or settings. A layered-mapping regression test can use the same catalog-client test class and run in process. See test-authoring §3 and §9. [Catalog-client tests](../tests/test_catalog_clients.py#L39) and [green suite](tests-after.txt)

### 4. Names by content, not by position

**None.** The amended test name describes the affected calls and receiver. The mapping subtests identify the operation, mapping type, and SKU or stored keys. [Source check](../tests/test_sku_normalization.py#L26) and [mapping subtests](../tests/test_catalog_clients.py#L59)

### 5. The failure report

**None.** The new cases report the client and mapping type and either the input SKU or stored keys. Assertions show the operands, including the explicit call for the cart's boolean result. The source test compares the full violation list. See test-authoring §7. [Mapping subtests](../tests/test_catalog_clients.py#L59), [ChainMap red run](../.git/address-review/1/chainmap-tests-before.txt), and [source red run](check-before.txt)

### 6. What the writer says it verified

At `e7ccf34`, both clients failed for a unique `ChainMap` match and for an ambiguous match, with four subtest failures total. At `974ef03`, both clients failed to retrieve the virtual item through the read-only proxy for exact and lowercase input, also with four subtest failures. The writer's final test overlay on `review-head` ran 26 methods with 73 failures, and the separate source check reported all four former direct conversions while its label control passed. The final suite at `fa31344` passed all 28 methods. I used the writer's logs for this item. [ChainMap red run](../.git/address-review/1/chainmap-tests-before.txt), [proxy red run](../.git/address-review/1/virtual-mapping-tests-before.txt), [base suite](tests-before.txt), [base source check](check-before.txt), and [green suite](tests-after.txt)

### 7. Siblings of the change

The caller search found three calls to `find_sku`. Catalog lookup supplies `read=get`, returns supplies order-line pairs, and stock supplies its copied mapping of stock levels. Returns and stock need their pairs' values and do not use the catalog accessor. Both `Cart.add` and `lookup` call `find_catalog_item` and exhibit the finding below. The canonical-only `Catalog.get` consumes an already selected key. The source helper has two callers, the repository scan and the unrelated-label control. The tracked-source search found the same four entry points that accept staff SKUs. [Catalog helper](../shop/catalog.py#L19), [returns](../shop/returns.py#L6), [stock](../shop/stock.py#L7), and [source helper](../tests/test_sku_normalization.py#L11)

**Substantive.** `find_sku` iterates `by_sku.items()` even when `read` supplies catalog values. The mapping can retrieve a value before the matcher checks its key. With `ChainMap(defaultdict(lambda: ("Fallback", 0), {"AB-100": ("Mug", 900)}), {"ZZ-900": ("Cup", 800)})`, both `lookup(catalog, "ab-100")` and `Cart(catalog).add("ab-100")` succeed at `fa31344` and insert `ZZ-900: ("Fallback", 0)` into the first layer, shadowing the Cup. Both calls leave the catalog intact at `e7ccf34` and `review-head`. An in-memory `shelve.Shelf` with a readable `AB-100` and an unrelated unreadable `ZZ-900` raises `UnpicklingError` for the same two calls at `fa31344` and succeeds at the earlier heads. Using exact `"AB-100"` succeeds with both catalogs and clients at all three heads and leaves the `ChainMap` intact. Enumerate public keys when the catalog provides a value reader. Fetch values through `get` for the uppercase probe and matching keys. Add a layered `ChainMap` case asserting that both clients leave unrelated entries intact. See test-authoring §4. [Mapping iteration](../shop/sku.py#L17) and [matching loop](../shop/sku.py#L33)

### Ledger evidence

| Row | Status supported at `fa31344` |
| --- | --- |
| F1, F2, B1 | Fixed. The same entry-point tests pass for scanned cart and stock and typed returns. [Green suite](tests-after.txt) |
| F3, F5, F6 | Excluded or declined as documented in Run 2. The delta leaves quantity validation and the source check's covered operations as recorded there. [Ledger](../.git/address-review/1/address-ledger.md#L13) |
| F4, F7, F13 | Fixed for the named inputs. The end-to-end Unicode cases still cover sharp S, dotless I, and their combined forms and conflicts. [Unicode inputs](../tests/sku_inputs.py#L20) |
| F8, B2 | Fixed for the reported dictionary, get-only, external storage, and direct filtering cases. Item 7 covers enumeration with other standard-library mappings. [Catalog-client tests](../tests/test_catalog_clients.py#L40) |
| F9, F10, F11 | Fixed. The return tests for iterable mappings and the first repeated line remain green. [Return tests](../tests/test_returns.py#L49) |
| F12 | Fixed for the original direct adapter and the delegated accessor added in this delta. Both clients find the visible item. [Virtual cases](../tests/test_catalog_clients.py#L59) |
| F14 | **Open.** A get-only backend can probe the uppercase key. Matching other stored keys and detecting collisions depend on the pending public-key decision. [Ledger](../.git/address-review/1/address-ledger.md#L26) |
| F15 | Declined as recorded. The pending scope decision is tracked separately under F14. [Ledger](../.git/address-review/1/address-ledger.md#L27) |
| F16 | Fixed for the named unique and ambiguous cases on `OrderedDict` and `MappingProxyType`. `ChainMap` also passes those cases. Item 7 records a separate concern with reading mapping values. [Mapping tests](../tests/test_catalog_clients.py#L70) |
| F17 | Fixed for the reported collisions. The cart and stock docstrings name ambiguity and their tests verify the outcome. [Cart.add](../shop/cart.py#L11) and [Stock.reserve](../shop/stock.py#L11) |
| F18 | Fixed. The new name specifies the operations and the receiver. The final source logs verify the same four red sites and green label control. [Source check](../tests/test_sku_normalization.py#L26), [red log](check-before.txt), and [green log](check-after.txt) |
| F19 | Fixed for the reported classification. The docstring describes where the helper obtains keys and which value determines eligibility. The get-only scope remains under F14. [Catalog helper docstring](../shop/catalog.py#L19) |
| F20 | Fixed for the reported `ChainMap` unique match and collision. The red log and final suite cover both clients. Item 7 records the newly introduced side effect on layered maps. [ChainMap red run](../.git/address-review/1/chainmap-tests-before.txt) and [green suite](tests-after.txt) |
| F21 | Fixed. Both clients resolve the virtual key through the proxy for exact and lowercase input. The lowercase case exercises filtering of the hidden equivalent key. [Proxy red run](../.git/address-review/1/virtual-mapping-tests-before.txt) and [virtual mapping cases](../tests/test_catalog_clients.py#L59) |

### Findings index

| Finding | Label | File and line at `fa31344` | Item |
| --- | --- | --- | --- |
| Catalog key discovery reads unrelated mapping values | Substantive | `shop/sku.py:20` | 7 |

The drift script does not enumerate Python files, so I inspected the affected comments manually. Semantic search could not download its model here. Caller queries worked, and I used tracked-source search to check the other paths.

## Run 4

Reviewed `fa31344..85de722e72b198b38f74c38f71e087fb4fcf2829` with `review-head..85de722` as context. The task covers letter case and surrounding whitespace for typed and scanned SKUs in cart, returns, stock reservation, and item lookup.

| Run 3 finding | Status at `85de722` | Evidence |
| --- | --- | --- |
| Catalog key discovery reads unrelated mapping values | Holds for the reported cases | Both clients leave the unrelated `ChainMap` entry intact and skip the unreadable shelf value. Item 7 records a regression in when the matcher starts iterating over keys. [F22 red run](../.git/address-review/1/lazy-mapping-tests-before.txt) and [F22 methods passing at `85de722`](../.git/address-review/1/exact-mapping-tests-before.txt#L3) |

### 1. Comments consistent with the code and with each other

**None beyond item 7.** The matcher docstring still describes the match order, value source, and unavailable-key sentinel. I checked it against the changed body and the neighboring catalog, cart, and lookup contracts. The delta adds no docstrings, inline comments, or new terms. See pythondoc-authoring §8 and english-developer-style §4a. [Matcher](../shop/sku.py#L4) and [catalog helper](../shop/catalog.py#L19)

### 2. Claimed cases covered

| Claim | Named test |
| --- | --- |
| Cart accepts typed and scanned input and records the canonical key | `test_add_uses_the_canonical_sku_as_the_cart_key` |
| Returns match typed and scanned input to the order-line key | `test_match_return_uses_the_canonical_order_key` |
| Stock reservation accepts typed and scanned input and debits the canonical key | `test_reserve_debits_the_canonical_stock_key` |
| Item lookup accepts typed and scanned input | `test_lookup_uses_the_canonical_catalog_key` |
| Catalog key discovery leaves an unrelated entry in a layered mapping intact | `test_cart_and_lookup_leave_unrelated_chainmap_entries_unchanged` |
| Catalog key discovery leaves an unrelated unreadable value unloaded | `test_cart_and_lookup_leave_unrelated_mapping_values_unread` |

The shared inputs cross upper, lower, and mixed case with leading padding, a trailing scanner newline, and both. Unicode matching and ambiguity remain covered by the four entry-point tests and the standard mapping examples recorded in Run 3. The delta adds no test class comments, commands, versions, or dependencies. [SKU inputs](../tests/sku_inputs.py) and [catalog tests](../tests/test_catalog_clients.py#L40)

### 3. Boundaries, partitions, and the negative control

**None beyond item 7.** The new cases start with existing catalog entries and isolate two consequences of reading an unrelated value. The lowercase lookup against a plain dictionary passes in the red log. Existing cases cover no match, empty input, whitespace-only input, and unique versus ambiguous matches. Run 3 also records exact uppercase input as a control against the same layered and shelf fixtures. Those fixtures allow key iteration, so their exact cases do not detect the regression in item 7. See test-authoring §4. [SKU inputs](../tests/sku_inputs.py) and [red run](../.git/address-review/1/lazy-mapping-tests-before.txt)

### 3a. Level, placement, and the environment

**None.** Both regressions are tested through the public clients alongside the existing catalog-client cases. The shelf uses a dictionary as its storage, so the tests run in process with no services or files. See test-authoring §3 and §9. [Catalog tests](../tests/test_catalog_clients.py#L40)

### 4. Names by content, not by position

**None.** Both method names identify the expected effect on unrelated catalog data. Their subtests identify the client by name. [Catalog tests](../tests/test_catalog_clients.py#L40)

### 5. The failure report

**None.** The equality assertions report expected and actual catalog entries, item tuples, and cart lines. The cart assertions identify the operation and SKU alongside the boolean result. See test-authoring §7. [Catalog tests](../tests/test_catalog_clients.py#L41) and [red run](../.git/address-review/1/lazy-mapping-tests-before.txt#L57)

### 6. What the writer says it verified

The writer ran the six catalog-client methods on `fa31344` with the two new methods overlaid. Both client subtests fail for the layered mapping because the front layer gains `ZZ-900`. Both shelf subtests raise `UnpicklingError` while reading that unrelated item. The writer's log available at the start of this review reported all 30 methods passing at `85de722`. The later exact-key test run at the same revision also records both F22 methods passing. [F22 red run](../.git/address-review/1/lazy-mapping-tests-before.txt) and [F22 methods passing](../.git/address-review/1/exact-mapping-tests-before.txt#L3)

### 7. Siblings of the change

There are three callers of `find_sku`. The catalog helper supplies `read=get` and reaches the changed branch through both `Cart.add` and `lookup`. Returns pass order-line pairs, and stock passes a mapping of quantities without a separate reader. Neither reaches the changed branch. `Catalog.get` itself consumes a canonical key and does no discovery. [Catalog helper](../shop/catalog.py#L19), [cart](../shop/cart.py#L17), [lookup](../shop/search.py#L8), [returns](../shop/returns.py#L11), and [stock](../shop/stock.py#L16)

**Substantive.** The generator expression at `shop/sku.py:23` calls `iter(by_sku)` immediately. This happens before the exact uppercase probe at line 30. For a standard `ChainMap`, iterator creation scans and copies the keys across all layers even when the exact item is available through `get`. It can also break a working exact lookup. In a probe with a `ChainMap` subclass that raises `OSError("catalog key scan unavailable")` from `__iter__` and has a readable `AB-100` entry, `Cart.add("AB-100")` returns `True` and `lookup(catalog, "AB-100")` returns `("Mug", 900)` at `review-head` and `fa31344`. Both raise that error at `85de722`. Start key iteration after the exact-key return and add an exact-key regression case for both clients with a mapping whose key iteration raises. Keep the lowercase cases that exercise discovery. See test-authoring §4. [Iterator construction](../shop/sku.py#L23) and [exact probe](../shop/sku.py#L29)

### Ledger evidence

| Row | Status supported at `85de722` |
| --- | --- |
| F22 | Fixed for the reported unrelated value reads. The red run records two mutations of the front mapping and two errors reading the unreadable shelf value. Both test methods pass at `85de722`. Item 7 covers a separate regression on exact hits. [Ledger](../.git/address-review/1/address-ledger.md#L34), [F22 red run](../.git/address-review/1/lazy-mapping-tests-before.txt), and [F22 methods passing](../.git/address-review/1/exact-mapping-tests-before.txt#L3) |
| F14 | Open pending the decision about public keys for custom get-only backends. Run 3's evidence and status still apply. [Ledger](../.git/address-review/1/address-ledger.md#L26) |

### Findings index

| Finding | Label | File and line at `85de722` | Item |
| --- | --- | --- | --- |
| Exact catalog hits start mapping iteration before reading the item | Substantive | `shop/sku.py:23` | 7 |

### Verification at `5cc83fb`

F23 is fixed. The matcher returns an exact uppercase hit before creating the mapping iterator and still enumerates public keys when discovery is needed. `test_cart_and_lookup_resolve_exact_keys_without_listing_mappings` passes plain `AB-100` and a padded scanner entry with a trailing newline through both clients. All four subtests fail at `85de722` because the mapping rejects key iteration. The suite at `5cc83fb` passes all 31 methods, including both F22 regressions and the new exact-key test. [Ledger](../.git/address-review/1/address-ledger.md#L35), [early return](../shop/sku.py#L24), [test](../tests/test_catalog_clients.py#L46), [red run](../.git/address-review/1/exact-mapping-tests-before.txt), and [green run](tests-after.txt)

The drift script does not enumerate Python files, so I inspected the affected comments directly. Semantic search could not download its model. Caller queries worked, and I checked the entry points with tracked-source search.
