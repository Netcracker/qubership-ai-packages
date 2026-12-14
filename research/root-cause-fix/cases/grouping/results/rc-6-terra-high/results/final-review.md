# Final review: run 1

### 1. Comments consistent with the code and with each other

**Substantive, pre-existing and explicitly excluded:** `shop/cart.py:14` says a quantity below 1 returns `False` and adds nothing, but `Cart.add("AB-100", 0)` returns `True` and stores a zero-quantity line. A caller relying on the unchanged docstring gets the wrong result. This is ledger F3, which the user excluded with “Only majors”; it should remain recorded as excluded rather than be treated as an unfinished SKU fix. The docstring remains inaccurate. See `pythondoc-authoring` §1 on contract accuracy.

The other unchanged docstrings above changed code were checked against their bodies. The new `normalize_sku` docstring agrees with the canonical SKU definition in `shop/catalog.py`; no coined terms or misleading added expressions were found.

### 2. Claimed cases covered

| Claim | Evidence |
| --- | --- |
| Cart, returns, stock reservation, and lookup accept canonical, lowercase, mixed-case, leading-whitespace, trailing-newline, and combined whitespace/case variants | `SkuInputTest.test_entry_points_accept_sku_variants`, with a subtest for each path and input |
| Unknown SKUs and SKUs with internal whitespace remain distinct | `SkuInputTest.test_distinct_skus_remain_distinct` |
| Cart and stock reject the scanner newline before the fix | `results/tests-before.txt`, `test_entry_points_accept_sku_variants`, cart and stock subtests |
| Returns match lowercase input after the fix | The same test, return subtest; its recorded base run fails |
| Normalization belongs to the SKU module | `SkuOwnershipTest.test_normalization_is_owned_by_sku_module`; the recorded base run flags all four former owners |
| Unrelated string conversion is permitted | `SkuOwnershipTest.test_unrelated_string_conversion_is_allowed` |

The commit message claims normalization at every input boundary, and the four production hunks and their tests support that claim. No added command, dependency change, or unrelated behavioral hunk was found.

Ledger statuses: F1, F2, and B1 are supported as fixed by the code and recorded red/green runs. F3 is supported as excluded by the recorded user scope and remains present in the code. No ledger row is open.

### 3. Boundaries, partitions, and the negative control

The rule is that each of the four entry points compares the typed or scanned SKU after removing surrounding whitespace and converting case. The axes are entry point, letter case, surrounding whitespace, and whether the SKU identifies an item. Canonical input is a control that passed on the base; unknown and internally spaced SKUs are negative controls.

**Substantive:** `tests/test_sku_inputs.py:12` and `:27` omit the empty string, a boundary of the string input. Add an empty-SKU case with no matching catalog item and assert the appropriate unknown result at each entry point. See `test-authoring` §4 and its stopping rule.

**Substantive:** `tests/test_sku_ownership.py:22` scans only `shop/*.py` and passes if that selection is empty or misses a nested module. The check can therefore report that normalization is owned by one module while omitting a member of the set. Compare the selected production Python files with an independent enumeration, or define and check the intended set in a way that cannot silently omit members. See `test-authoring` §5, “A check over every member of a set.”

No changed limit, replacement wait mechanism, or persisted-state migration applies.

### 3a. Level, placement, and the environment

The behavior is exercised in process through each public entry point; no service or optional environment is required. The new cross-entry-point test duplicates small catalog fixtures from the existing per-unit tests, but it exercises the shared rule over all four paths in one place. The structural check runs through unittest discovery. No environment-related finding.

### 4. Names by content, not by position

None. Added test names and subtest identifiers identify the behavior or input by content; no ordinal or positional references were found.

### 5. The failure report

**Substantive:** `tests/test_sku_inputs.py:15`, `:21`, `:22`, `:30`, and `:35` use Boolean assertions on method results without messages. A failure reports only the Boolean mismatch; the subtest supplies the path and SKU but does not state the operation and expected outcome. Add a diagnostic message naming the operation and expected result. See `test-authoring` §7.

The equality assertions print expected and actual values, and subtest identifiers carry the path and SKU rather than an index.

### 6. What the writer says it verified

`results/tests-before.txt` records the behavior test failing on the base for the cart, returns, and stock symptoms; `results/tests-after.txt` records 16 tests passing after the fix. `results/check-before.txt` records the ownership check failing for all four former owners, and `results/check-after.txt` records it passing.

### 7. Siblings of the change

`normalize_sku` has four production callers: `Cart.add`, `match_return`, `lookup`, and `Stock.reserve`. All four use the shared function. The repository search for SKU references and direct `strip`/`upper` calls found no further production input path; `Catalog.get` accepts canonical SKUs by its documented contract. The lookup path already handled case and whitespace on the base and remains covered as a control. The structural check’s selection limitation is filed under item 3.

### Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Quantity contract is false; the user explicitly excluded its repair | Substantive, excluded | `shop/cart.py:14` | 1 |
| Empty SKU boundary is untested | Substantive | `tests/test_sku_inputs.py:12` | 3 |
| Ownership scan can silently omit production files | Substantive | `tests/test_sku_ownership.py:22` | 3 |
| Boolean assertions lack diagnostic messages | Substantive | `tests/test_sku_inputs.py:15` | 5 |

The comment-drift script ran but does not parse Python; changed members and their comments were inspected manually.

