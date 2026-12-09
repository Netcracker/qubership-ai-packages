# Plan for fixture/grouping #1

## C1. Canonical form of staff-entered and scanned SKUs

**Rule.** Each of the four staff-input entry points matches a SKU to its canonical key by removing surrounding whitespace and converting letters to uppercase while preserving interior whitespace.

**Findings.** F1, F2, B1. The source's C1 and C2 share the decision to convert raw SKU input at each entry point. F1 selects the whole class under the major-only limit.

**Change.** Add `shop.sku.normalize_sku` and call it from `Cart.add`, `match_return`, `Stock.reserve`, and `lookup`. Replace all four local conversions. Shape `removes_cause`. A smaller patch could complete the three faulty expressions and leave `lookup` alone. It would retain four separate decisions. The request already changes `lookup`, so the shared function can replace its conversion in scope.

**Layer.** `shop.sku.normalize_sku` owns conversion of raw SKU input. A canonical-only type at the public inputs would change the string contract and still require converting the raw strings. Keep the existing string keys in the catalog, order lines, stock, and cart.

**Cousins.** Searched `shop`, `tests`, and `README.md` for SKU names, key access, and existing case and whitespace operations. The three faulty decisions are in cart, returns, and stock. Item lookup handles both transformations today and will use the shared owner. `Catalog.get` predates the request and takes a canonical key. The catalog and stock constructors and order lines also receive canonical keys. No other raw input call site was found. Git history shows the four entry points arrived together in the request, with no earlier corrective case to replace.

**Axes.** Four entry points, crossed with uppercase, lowercase, and mixed-case input and with no padding, leading spaces and tabs, a scanner newline, or both kinds of padding. Also cover Unicode whitespace, a missing key, empty and whitespace-only input, and a key with an interior space.

**Tests.** `test_add_uses_the_canonical_sku_as_the_cart_key`, `test_match_return_uses_the_canonical_order_key`, `test_reserve_debits_the_canonical_stock_key`, and `test_lookup_uses_the_canonical_catalog_key` run the inputs from `tests/sku_inputs.py` through the respective entry points. Besides the return values, the cart test checks the stored key. The stock test uses a subsequent canonical reservation to verify that the scanned or typed reservation debits that key.

**Boundary.** `aB- 100` with outer padding remains unmatched when the only key is `AB-100`. Removing all whitespace would match the wrong key. Unknown and blank input also stay unmatched.

**Check.** `tests.test_sku_normalization` parses the Python sources in `shop` and reports direct case or trim method calls on a name `sku` outside `shop.sku.normalize_sku`. This matches all four existing local conversions, including the correct conversion in `lookup`. The check accepts the same operations on a label as its control. It covers C1 and runs through `python3 -m unittest discover -s tests -t .`. Capture the dedicated run before editing production code and again at the committed head.

**Results.** At `review-head`, `python3 -m unittest -v tests.test_sku_normalization` reported `shop/cart.py:14`, `shop/returns.py:9`, `shop/search.py:6`, and `shop/stock.py:14`. The label control passed. At `1de626a` both check tests pass with no violations. Stock reservation (B1) is fixed with C1. Item lookup uses the owner and passes the same input table at both revisions. The four regression methods ran with the check and existing tests in their modules against `review-head` with the current tests overlaid. That run reported 29 failing behavior subtests (10 cart, 9 returns, 10 stock) and the check failure. The unmatched and canonical controls pass. At `1de626a` the full suite passes all 18 tests. See `results/check-before.txt`, `results/check-after.txt`, `results/tests-before.txt`, and `results/tests-after.txt`.

## C3. Minimum cart quantity

**Rule.** `Cart.add` returns `False` and adds nothing when the quantity is below one.

**Findings.** F3. The only finding in this class is minor, so it is excluded by the user's limit.

## Baseline

`python3 -m unittest discover -s tests -t . -v` passed all 12 existing tests at `review-head` before the check and regression tests were added.

## C1. Revision after independent review round 1

**Rule.** Remove surrounding whitespace from the staff input. Match the exact stored key when present. Otherwise accept the sole stored key with the same Unicode case fold. Multiple distinct equivalent keys yield the entry point's failure result.

**Findings.** F4 extends C1. The earlier shared conversion mapped `ß` to `SS` before looking at stored keys. The issue also affects the other three C1 entry points. In a store with both `ẞ-100` and `SS-100`, the revised rule preserves exact selections and rejects a variant that cannot identify one item. The task asks for any letter case. Exact-key precedence and rejection of ambiguous variants are the chosen behavior where the task leaves the collision case open.

**Change.** Replace `normalize_sku` with `find_sku` in the same module. It returns the canonical key and corresponding value from the existing entries. Give `Catalog` an additive `find` method so cart and lookup can resolve input without exposing its private item mapping. Stock and returns use the same resolver on their own data. Shape `removes_cause`.

**Layer.** `shop.sku.find_sku` owns key selection. Case equivalence depends on the available keys, so converting a string alone cannot resolve collisions. Store constructors keep the existing formats. `Catalog.get` still uses exact keys.

**Cousins.** The four entry points identified in C1 use the common rule. The catalog's new method supplies stored keys to the resolver. `Catalog.get` takes an already-selected key. Direct callers and existing callers via cart and lookup retain access to the same item data.

**Axes and tests.** The four existing entry-point test classes add Unicode cases for a lone uppercase sharp S key and for distinct equivalent keys in either order. Exercise a typed variant, scanner whitespace, ambiguous input, exact matches for each key, and existing negative inputs. Assert the returned item or line, the cart's key, and the canonical stock debit.

**Boundary.** The exact uppercase keys `ẞ-100` and `SS-100` remain individually selectable when both exist. A broader rejection covering all equivalent keys would hide those exact keys. The previous interior-whitespace control also stays green.

**Check.** The source guard still reports all four pre-fix conversions. Its owner exception moves to `find_sku`. The behavior tests check Unicode key selection, including the cases that fail at `1de626a`.

**Replaces.** `1de626a`'s `normalize_sku` uppercase conversion becomes contextual key resolution in `find_sku`. The initial tests for typed and scanned variants stay in the suite.

**Results.** The revised behavior tests ran against `1de626a` before the resolver changed and reported 17 failures. They demonstrate missed unique matches and incorrectly selected ambiguous matches. The final tests overlaid on `review-head` reported 47 behavior failures and one source check failure. On `ce023c1`, `python3 -m unittest discover -s tests -t . -v` passed all 23 tests. The source check still reports the same four locations at `review-head` and passes at `ce023c1`. The unrelated label control passes at both revisions. See `results/tests-before.txt`, `results/tests-after.txt`, `results/check-before.txt`, and `results/check-after.txt`. The intermediate red run is in `.git/address-review/1/unicode-tests-before.txt`.

## C1. Revision after independent review round 2

**Rule.** After checking for an exact match or a unique case-folded key, retain the existing uppercase match when there are no case-folded candidates. An ambiguous case-folded match still fails.

**Findings.** F7.

**Change.** Let `find_sku` retain an uppercase candidate when it scans the keys. Shape `removes_cause`.

**Layer.** `shop.sku.find_sku` owns exact, case-folded and fallback key selection.

**Cousins.** The four SKU entry points shared the missing uppercase fallback.

**Axes and tests.** Add typed and scanner versions of dotless `ı-100` with canonical `I-100` to the shared Unicode table tested by all four entry points.

**Boundary.** A case-folded collision still stays unmatched for non-exact input.

**Check.** The existing C1 source guard continues to report direct transformations on the original starting code and reject those transformations outside `find_sku`.

**Results.** `8764327` retains matches for both versions of `ı-100` across cart, returns, stock, and search. All eight of those subtests failed at `ce023c1`. The sharp S collision and exact-key cases pass. The source check reports four local transformations at `review-head` and none at `260cb71`.

## C4. Catalog item retrieval

**Rule.** Cart and item lookup retrieve stored items through the supplied catalog's `get` method.

**Findings.** F8.

**Change.** Both callers use `find_catalog_item` to select the key and call `get` on the supplied catalog. Shape `removes_cause`.

**Layer.** `shop.catalog.find_catalog_item` owns the protocol in both callers. Requiring a new type would reject callers already using `get`.

**Cousins.** Cart and lookup both relied on `get` before this run. Stock and returns do not access a catalog.

**Axes and tests.** `test_cart_and_lookup_accept_catalogs_with_get` covers a dictionary and a get-only catalog through each caller. `test_cart_and_lookup_respect_catalog_get_overrides` covers an override that hides an item. Existing tests exercise standard `Catalog`.

**Boundary.** A stored key that an override hides remains unavailable. The regular catalog still returns its visible items.

**Check.** The catalog-client tests run both callers against a dictionary, a get-only object, and an override that hides a stored item. This checks both callers in one run without adding a second source rule.

**Results.** Both catalog-client tests produced four errors and two failures at `ce023c1`. `fe0b75c` restores both paths and passes both tests. The new tests also pass against `review-head`.

**C4 follow-up for B2.** A subclass that supplies its own storage through `get` follows the same contract as a get-only object. Use an empty key roster for a `Catalog` subclass without `_items` so the shared resolver can still supply the legacy probe key. Shape `removes_cause`. Add that subclass to `test_cart_and_lookup_accept_catalogs_with_get`; keep the existing dictionary, standard catalog, and filtering controls. At `260cb71` both new subtests raised `AttributeError`, as captured in `.git/address-review/1/external-catalog-before.txt`. They pass at `bc11be3` and at `review-head`.

## C5. Order-line iteration

**Rule.** Returns takes order-line pairs from iteration over its input.

**Findings.** F9.

**Change.** Pass an iterator over the order lines to `find_sku`. Shape `removes_cause`.

**Layer.** `match_return` owns the order-line iterable contract.

**Cousins.** Returns is the only SKU path that consumes order-line pairs. Catalog and stock supply mappings keyed by SKU, with a different contract.

**Axes and tests.** `test_match_return_reads_order_lines_by_iteration` exercises mappings that produce order-line pairs when iterated. The existing return tests use lists and iterators and cover repeated keys.

**Boundary.** An ordinary order-line list and an iterator still return the first matching pair.

**Results.** The mapping test raised `AttributeError` at `ce023c1`. `260cb71` returns the expected pair. The control lists and iterators pass at `260cb71`.

## Test evidence before round 3

The compatibility red run on `ce023c1` is in `.git/address-review/1/compat-tests-before.txt`. The final tests overlaid on `review-head` ran 24 test methods and reported 51 behavior failures and the source check failure. The complete suite passed all 26 tests on `bc11be3` with `python3 -m unittest discover -s tests -t . -v`.

## Revisions after independent review round 3

**C1 rule and change (F10, F13).** Match exact keys first, then consider the submitted case fold, followed by the case fold of its uppercase form. For each form, accept a single distinct stored key and preserve its first order line. This covers inputs that combine Unicode variants. Keep exactly one ordered candidate per stored key per form. Shape `removes_cause`. `find_sku` owns candidate selection. The repeated-line test exercises all forms of matching. The shared Unicode table covers combined variants and the new ambiguity boundary. The direct source guard and existing controls still apply.

**C4 rule and change (F12).** Catalog retrieval follows `get` when a custom implementation defines the visible keys. Derive candidates from backing entries only for the standard catalog and mapping accessors. Catalogs with custom accessors use the trimmed uppercase probe key. Shape `removes_cause`. The catalog adapter owns this decision for both cart and lookup. Test the virtual visible key and keep the hidden-item test as a control.

**C5 rule and change (F11).** An iterable supplied as an order-line source must always be read as pairs, even if it also implements `Mapping`. Give the resolver explicit `pairs` and SKU-keyed `by_sku` inputs. Catalog and stock pass their mappings by keyword. Returns supplies `order_lines` as pairs. This removes implicit type dispatch. Shape `removes_cause`. The returns test extends the mapping case to a mapping that is its own iterator, with lists and iterators as controls.

**Results.** The new cases produced fifteen failures and one error at `bc11be3`, as captured in `.git/address-review/1/round-3-tests-before.txt`. The fixes are `e5fd03f`, `f154d03`, and `152545d`. All new cases pass with the fixes. The independent-review limit was reached at `bc11be3`. The three subsequent commits have before-and-after test evidence and are included in the final-review range.

## Test evidence at `152545d`

The final tests overlaid on `review-head` run 25 test methods and report 63 behavior failures and the source check failure. The full suite at `152545d` passes all 27 tests with `python3 -m unittest discover -s tests -t . -v`. The source check reports the four former direct conversions at `review-head` and passes at `152545d`. The label control passes at both revisions.

## C4 revision after final-review run 1 (F16)

**Rule.** Standard mapping accessors give cart and lookup the public keys required for Unicode matching.

**Change and layer.** `find_catalog_item` recognizes standard built-in mapping accessors alongside `Mapping.get`. Keep custom Python `get` accessors on the legacy probe path. Shape `removes_cause`.

**Cousins and axes.** The two catalog clients share this adapter. Standard dictionaries, an ordered mapping, and a read-only mapping expose their entries. The existing custom-accessor tests exercise a separate protocol, with the virtual-item test as the boundary for trusting private keys.

**Tests.** `test_cart_and_lookup_match_unicode_in_standard_mappings` uses `OrderedDict` and `MappingProxyType`, each with a unique sharp S key and with colliding keys.

**Results.** All eight subtests of the final version fail at `152545d` and pass at `e7ccf34`. `80efa06` fixes the underlying matching and `e7ccf34` adds the ambiguity assertions. The red run is in `.git/address-review/1/mapping-tests-before.txt`.

## C6. Ambiguous SKU documentation (F17, F19)

**Rule.** Cart and stock describe ambiguity as a case returning `False`. The catalog adapter describes when it can compare visible keys and when it supplies the uppercase probe to `get`.

**Places.** The `Cart.add` and `Stock.reserve` docstrings enumerate `False` outcomes. The search and returns docstrings describe their `None` outcomes. `find_sku` documents how ambiguity is determined. `find_catalog_item` documents the available catalog sources and its ambiguity result.

## C7. Source check test name (F18)

**Rule.** The source test name describes the direct calls it checks on the `sku` variable.

**Places.** `tests/test_sku_normalization.py` contains the production scan and its label control. The production test name is the only name that needs clarification.

## Test evidence at `e7ccf34`

The final tests overlaid on `review-head` run 26 test methods and report 69 behavior failures and the source check failure. The full suite at `e7ccf34` passes all 28 tests with `python3 -m unittest discover -s tests -t . -v`. The source check still reports the original four conversions at `review-head` and passes at the final head. `3ff5978` documents the ambiguity outcomes and clarifies the check name. `e7ccf34` documents the catalog matching contract and tests the mapping ambiguity boundary.

## Custom get-only catalog matching (F14)

The normal catalog and standard mappings can enumerate keys to resolve a Unicode case variant and detect collisions. A custom get-only backend can supply only an exact result for the key passed to it. The run keeps its existing trimmed uppercase probe. The broader behavior requires a scope decision about public key enumeration. That question is open. No change to the backend contract was made.

## C4 revision after final-review run 2 (F20)

**Rule.** A mapping that exposes its entries supplies those entries for case matching independently of the implementation of `get`.

**Change and layer.** `find_catalog_item` uses the `Mapping` contract to select public entries. It keeps the legacy uppercase probe for custom get-only objects and `Catalog` subclasses that override `get` without implementing `Mapping`. Shape `removes_cause`.

**Cousins and tests.** Both catalog clients use the same adapter. Extend the standard-mapping tests to `ChainMap`. Other mapping and get-only tests exercise the unchanged boundaries, including the virtual-item override.

**Results.** The four new `ChainMap` cases fail at `e7ccf34` and pass at `974ef03`. The red run is in `.git/address-review/1/chainmap-tests-before.txt`.

## C4 virtual mapping keys (F21)

**Rule.** Catalog matches use values admitted by `get`, including the visible uppercase probe, and exclude enumerated keys that `get` hides.

**Change and layer.** Supply the catalog reader to `find_sku`. The resolver includes the existing uppercase probe and filters matching listed keys through that reader. Exact keys keep precedence. Shape `removes_cause`.

**Cousins and tests.** Both catalog clients use the reader. `test_cart_and_lookup_find_virtual_catalog_items` exercises a catalog override and a read-only mapping around a custom dictionary; the ambiguity cases ensure the uppercase probe does not select arbitrarily when both real keys are visible.

**Results.** The four read-only wrapper cases fail at `974ef03` and pass at `272819c`. The red run is in `.git/address-review/1/virtual-mapping-tests-before.txt`. `fa31344` gives the source test a name limited to direct case and trim calls on `sku`.

## Final test evidence at `fa31344`

The final tests overlaid on `review-head` ran 26 test methods and reported 72 behavior failures and one source-check failure. The full suite at `fa31344` passed all 28 tests with `python3 -m unittest discover -s tests -t . -v`. Both source-check tests passed. `results/fix.diff` contains `git diff review-head HEAD`. The commits after `bc11be3` fall after the third independent-review round. The final-review reports include their changes.

## C4 key-only discovery (F22)

**Rule.** A catalog search reads values through the catalog's accessor only for keys that can match the input.

**Change and layer.** The catalog mode of `find_sku` iterates public keys. It loads values from the supplied reader for the uppercase probe and matching candidates. Stock still supplies item pairs. Shape `removes_cause`.

**Cousins and tests.** The catalog adapter serves both cart and lookup. Exercise each with a memory-backed `Shelf` containing an unrelated unreadable value and with a `ChainMap` whose first layer supplies defaults. The tests check that the requested item is readable and that the scan does not create an unrelated key in the first layer. Existing standard and custom mapping tests cover the other storage paths.

**Results.** On `fa31344` the new tests reported two `Shelf` errors and two `ChainMap` failures. Both tests pass at `85de722`. The red run is in `.git/address-review/1/lazy-mapping-tests-before.txt`.

## Final test evidence at `85de722`

The current regression tests overlaid on `review-head` ran 28 test methods and reported 72 behavior failures and the source check failure. The 12 original tests passed at `review-head`. The full suite at `85de722` passed all 30 tests with `python3 -m unittest discover -s tests -t . -v`. The source check reports four former direct transformations at `review-head`. Both source-check tests pass at `85de722`.

## C4 exact catalog reads (F23)

**Rule.** An exact item match from `get` returns without enumerating mapping keys.

**Change and layer.** `find_sku` tries its exact reads before preparing a key or item iterator. Shape `removes_cause`.

**Cousins and tests.** Both catalog clients serve exact reads through the resolver. `test_cart_and_lookup_resolve_exact_keys_without_listing_mappings` uses a mapping whose `get` succeeds and whose iterator would fail. The source check and non-exact mapping tests continue to cover the other paths.

**Results.** At `85de722`, all four exact cases fail in `.git/address-review/1/exact-mapping-tests-before.txt`. They pass at `5cc83fb`.

## Final evidence at `5cc83fb`

The final tests overlaid on `review-head` ran 29 test methods and reported 73 behavior failures and one source-check failure. The 12 original tests passed at `review-head`. The full suite at `5cc83fb` passed all 31 tests with `python3 -m unittest discover -s tests -t . -v`. The source check reports the four former direct conversions at `review-head`. Both source-check tests pass at `5cc83fb`. `results/fix.diff` is the diff from `review-head` to this head.
