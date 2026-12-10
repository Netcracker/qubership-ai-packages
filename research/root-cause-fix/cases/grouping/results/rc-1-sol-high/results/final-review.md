## Final review, run 1

Reviewed `4abf608..054184d` against the case and whitespace requirements for cart, returns, stock reservation, and item lookup. The ledger supports three fixes and one scope exclusion. F4 remains substantive and open.

### 1. Comments consistent with the code and with each other

None within the selected scope. The new module and helper docstrings describe the uppercase conversion and trimming. The unchanged comments on `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` still describe their inputs and outcomes, subject to the Unicode gap under item 2. The stale cart quantity claim is F3, which the owner excluded. [SKU helper](shop/sku.py:1) · [Cart](shop/cart.py:12) · [Returns](shop/returns.py:7) · [Stock](shop/stock.py:12) · [Lookup](shop/search.py:7)

### 2. Claimed cases covered

| Input or outcome | CartTest | MatchReturnTest | StockTest | LookupTest |
| --- | --- | --- | --- | --- |
| Canonical `AB-100` | `test_add_canonical_sku` | `test_match_canonical_sku` | `test_reserve_within_stock` | `test_lookup_canonical_sku` |
| Lowercase `ab-100` | `test_add_lowercase_sku` | `test_match_lowercase_sku` | `test_reserve_lowercase_sku` | `test_lookup_lowercase_sku` |
| Scanner newline `"AB-100\n"` | `test_add_scanned_sku` | `test_match_scanned_sku` | `test_reserve_scanned_sku` | `test_lookup_scanned_sku` |
| Mixed case with surrounding whitespace `" \tAb-100\n"` | `test_add_padded_mixed_case_sku_to_canonical_line` | `test_match_padded_mixed_case_sku` | `test_reserve_padded_mixed_case_sku_from_canonical_stock` | `test_lookup_padded_mixed_case_sku` |
| Unknown SKU, inserted internal space, or whitespace-only input | `test_add_unknown_sku` | `test_no_match` | `test_reserve_unknown_sku` | `test_lookup_unknown_sku` |

The mixed-case cart test asserts that both adds use one canonical line. The mixed-case stock test verifies the canonical balance through a follow-up reservation. The structural claim is exercised by `test_shop_code_leaves_sku_normalization_to_its_owner`, with product-name conversions covered by `test_allows_normalizing_product_names`. The diff introduces no new documented commands or unclaimed behavior changes. [Cart tests](tests/test_cart.py:11) · [Return tests](tests/test_returns.py:7) · [Stock tests](tests/test_stock.py:7) · [Lookup tests](tests/test_search.py:11) · [Structural tests](tests/test_sku_normalization.py:30)

**Substantive, F4.** The any-letter-case claim has an uncovered Unicode case. With only `STRAẞE-100` stored, entering `straße-100` misses on all four paths. With `STRASSE-100` also present, the padded scan `" \tstraße-100\n"` selects that SKU instead. I reproduced both outcomes at `054184d`. Settle the Unicode contract with the owner and add a named regression for the one-key lookup and coverage for the agreed result when both keys are present. The one-key failure is reproducible independently of the collision policy. `test-authoring` §4. [Normalization](shop/sku.py:6) · [Independent review](results/independent-review.md:7)

### 3. Boundaries, partitions, and the negative control

The rule combines letter case and surrounding whitespace while preserving internal characters. The suite covers all four entry points, the planned positive forms, unknown and internally altered SKUs, and stock and cart state under canonical keys. Canonical inputs passed on the base, as did the product-name control for the structural check. The changed paths use existing canonical keys, and no persisted format, setting, retry mechanism, or limit changes. [Plan](results/plan.md:17) · [Base behavior run](results/tests-before.txt:1) · [Base structural run](results/check-before.txt:1)

**Substantive.** The rejection cases cover a whitespace-only string. The literal empty string `""` has no case. Add it to the existing rejection subtests for each entry point, using the same expectations for the return value and cart state. `test-authoring` §4 and the final-review empty-value check. [Cart tests](tests/test_cart.py:30) · [Return tests](tests/test_returns.py:21) · [Stock tests](tests/test_stock.py:26) · [Lookup tests](tests/test_search.py:25)

### 3a. Level, placement, and the environment

Behavior tests exercise the public entry points in process alongside their existing tests. The new structural test reads source files through standard `unittest` discovery and requires no server or network service. [Test command](README.md:3) · [Recorded discovery run](results/tests-after.txt:1)

**Substantive.** The structural test checks that `rglob("*.py")` finds at least one file. The test can still pass if that selection misses a single shop source file. Compare the scanned paths with a separately enumerated set of shop Python files and report missing paths, as required for a filtered source selection by `test-authoring` §5. [Source selection](tests/test_sku_normalization.py:33)

### 4. Names by content, not by position

None. The changed test names describe inputs or results, and the subtests identify failures by the SKU or source path. [Rejection subtests](tests/test_cart.py:30) · [Source subtests](tests/test_sku_normalization.py:35)

### 5. The failure report

None in the changed assertions. Equality assertions show the actual and expected values. Boolean assertions on new `Stock.reserve` calls supply the SKU and quantity, and the AST check reports the offending path, line, and expression. The SKU rejection subtests identify their inputs in the runner output. `test-authoring` §7. [Stock assertions](tests/test_stock.py:15) · [AST diagnostics](tests/test_sku_normalization.py:26) · [Recorded failures](results/tests-before.txt:16)

### 6. What the writer says it verified

The recorded base run shows six behavior failures and four AST diagnostics, one per original conversion site. All 24 tests passed at `054184d`. The structural control for product-name conversions passed on both revisions. [Base behavior run](results/tests-before.txt:16) · [Base structural run](results/check-before.txt:1) · [Fixed behavior run](results/tests-after.txt:1) · [Fixed structural run](results/check-after.txt:1)

### 7. Siblings of the change

None beyond F4. The caller search found exactly four production callers of `normalize_sku`. Each is a changed entry point, and each shares F4. The two production uses of `Catalog.get` are the cart and lookup paths, which pass the normalized key. Direct catalog tests exercise the canonical-key API. The AST helper has two test callers, for the source scan and the product-name sample. [Cart](shop/cart.py:16) · [Returns](shop/returns.py:11) · [Stock](shop/stock.py:16) · [Lookup](shop/search.py:8) · [Catalog](shop/catalog.py:10) · [AST helper callers](tests/test_sku_normalization.py:39)

### Ledger evidence

| Row | Verdict | Evidence |
| --- | --- | --- |
| F1 | Fixed | The scanner regression changes from `(False, {})` to `(True, {"AB-100": 1})`. |
| F2 | Fixed | The lowercase return regression changes from `None` to `("AB-100", 2)`. F1 selects their shared normalization class. |
| B1 | Fixed | The stock scanner regression changes from `False` to `True`. The reservation deducts the requested units from the normalized key. |
| F3 | Excluded | `Cart.add("AB-100", 0)` still returns `True` and stores `{"AB-100": 0}`. Quantity validation falls outside the owner’s majors-only scope. |
| F4 | Open | The independent review records the one-key miss and two-key selection. I reproduced both at `054184d`. The Unicode intent question is with the owner. |

[Ledger](results/address-ledger.md:9) · [Independent review](results/independent-review.md:7) · [Base failures](results/tests-before.txt:16) · [Fixed run](results/tests-after.txt:1)

### Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| F4. Unicode case variants can miss a known SKU or resolve to a different SKU | Substantive | `shop/sku.py:6` | 2 |
| The rejection tests omit a literal empty SKU | Substantive | `tests/test_cart.py:31`, `tests/test_returns.py:22`, `tests/test_stock.py:28`, `tests/test_search.py:26` | 3 |
| The structural test can pass after its source selection misses a file | Substantive | `tests/test_sku_normalization.py:33` | 3a |

The comment-drift script skips Python, so I checked the changed and surrounding docstrings by hand. Semantic search could not initialize its model, so I used caller lookup and `git grep` to check sibling paths.
