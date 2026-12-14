# Run 1

1. Comments consistent with the code and each other — Substantive, pre-existing and explicitly excluded: shop/cart.py:14 promises quantity below 1 returns False and adds nothing, but :16–20 returns True and adds the quantity. A reader would rely on a false contract; repair behavior or correct the contract when F3 is in scope (pythondoc-authoring §§1, 7b). Since the user excluded F3, this is not a request to change that behavior in this task. Other unchanged docstrings in returns.py, search.py, and stock.py match the SKU change. No added comments, coined terms, or misleading expressions. The drift script returned no output for these Python files, so I inspected the comments manually.

2. Claimed cases covered — The task's four entry points, canonical/lower/mixed case, no whitespace/spaces/newline/mixed surrounding whitespace are covered by test_entry_points_accept_case_and_surrounding_whitespace; canonical result or stock depletion is asserted. Unknown and internally different SKUs are covered by test_distinct_skus_remain_unknown. Commit's shared owner is checked by test_entry_points_use_sku_normalizer. No class-comment claims, newly documented commands, or unclaimed behavior hunks. Ledger: F1, F2, B1 fixed statuses are supported by production code and corresponding test cases. F3 excluded status is supported by its distinct quantity cause and recorded user instruction. No open ledger rows.

3. Boundaries, partitions, negative control — Substantive: tests/test_sku_inputs.py:14–15,30–38 do not cover the empty string or whitespace-only SKU, the empty boundary of the varied input. Add these cases at all four entry points and assert the expected unknown result (§3; test-authoring §4). Canonical inputs are controls that pass on base, unknown and internal whitespace are independent invalid cases. No migrated persisted state, mechanism, setting, or limit.

3a. Level, placement, environment — Substantive, request: tests/test_sku_inputs.py:12–38 place behavior tests in a new class and duplicate fixtures already in tests/test_cart.py, tests/test_returns.py, tests/test_stock.py, and tests/test_search.py. Move each unit's cases beside its existing tests and reuse its fixture where applicable (final-review §3a; test-authoring §9). They run in-process, no optional service. Keep the cross-entry structural check separately if useful.

4. Names by content — None. New names and subtest identifiers name SKU content or entry point, not position.

5. Failure report — Substantive: tests/test_sku_inputs.py:19,25–26,34,37 use boolean assertions on results with no message, so failures print only True/False. Add messages naming the call and input (test-authoring §7). Lines 48–49 use Boolean comparisons but their filename-only messages do not identify the function or the prohibited call; report the function and offending call or missing call. Other equality assertions print operands; subtests identify entry and SKU.

6. What the writer says it verified — .git/address-review/1/plan.md:16 states 30 failing subtests on base, including three defective entry points, then 15 tests pass. The named results/check-before.txt and check-after.txt are absent from the ledger directory; the statement exists but underlying output cannot be inspected. No mutation verdict is stated.

7. Siblings — normalize_sku has exactly four callers, cart.add, match_return, search.lookup, and stock.reserve; all call it on raw input. Catalog.get is deliberately canonical-only by its docstring; its two callers cart and search normalize first. No other strip/upper sites in shop. Substantive structural coverage issue: tests/test_sku_inputs.py:42–43 enumerates only four known sites; a future new SKU entry point bypassing the helper will not be discovered. Replace or complement the fixed list with a check discovering members of the SKU input class (root-cause-fix class check). No added set or remedy rows.

Findings index: stale quantity comment (substantive, excluded), missing empty SKU boundary (substantive), placement (substantive, request), boolean assertion diagnostics (substantive), closed-list class check (substantive). Taste: none. Churn: none. Drift script output could not identify Python comments; manual inspection supplied that check.

# Run 2

| Previous substantive finding | Status | Evidence |
| --- | --- | --- |
| Cart quantity comment is inaccurate | Declined for this scope | F3 remains excluded by the recorded “Only majors” instruction. |
| Empty and whitespace-only SKUs missing | Resolved | `UNKNOWN_SKUS` includes both; each entry-point test uses it. |
| Behavioral tests placed away from their units | Resolved | Cases now sit in the four existing unit test classes; mutable state is fresh for each subtest. |
| Boolean assertion diagnostics | Resolved | New boolean assertions name the call and input; structural assertions name the file and function. |
| Discovery limited to a fixed entry-point list | Reshaped | The new discovery check misses keyword-only and positional-only `sku` parameters, as described under item 7. |

### 1. Comments consistent with the code and with each other

No comments or docstrings were added or changed in `3052cf0..HEAD`. The previously reported inaccurate quantity comment remains excluded under F3. There are no new coined terms or misleading uncommented expressions.

### 2. Claimed cases covered

The four `test_sku_input_variants` methods cover cart, returns, stock reservation, and lookup. Each exercises canonical, lowercase, and mixed-case SKUs with no whitespace, spaces, scanner newline, and combined surrounding whitespace. Each also exercises unknown, internally different, empty, and whitespace-only input. Cart lines, returned order line, stock depletion, and lookup result are checked.

`test_entry_points_use_sku_normalizer` checks the four named entry points; `test_sku_functions_do_not_normalize_locally` checks discovery, subject to item 7. `test_normalization_check_ignores_other_values` supplies a control. There are no test class comment claims, documented commands, or unclaimed behavior changes.

Ledger evidence: F1, F2, and B1 are supported by the production paths and behavioral tests; F3 is explicitly excluded; R2, R3, and R4 are supported by the new cases, placement, and diagnostics. R1 is only partly supported because discovery misses the cases in item 7.

### 3. Boundaries, partitions, and the negative control

Empty and whitespace-only inputs are covered along with distinct and internally spaced SKUs. Canonical inputs provide a base-green control, and the discovery check has a non-SKU `strip` control. No persisted format, mechanism, setting, or limit changes.

### 3a. Level, placement, and the environment

The behavior tests run in-process beside the existing tests for each unit. They require no optional service or environment.

### 4. Names by content, not by position

None. New test and subtest names identify the SKU or operation rather than an ordinal.

### 5. The failure report

None. New boolean assertions identify the call and input, equality assertions print operands, and subtests identify their input.

### 6. What the writer says it verified

The plan states a red run on the original base and a passing run after the fix. `results/check-before.txt` shows the discovery check identifying pre-fix local normalization, and `results/tests-before.txt` shows behavioral failures; the corresponding after files report passing runs.

### 7. Siblings of the change

`normalize_sku` has four production callers: `Cart.add`, `match_return`, `lookup`, and `Stock.reserve`; each passes the input SKU. `Catalog.get` is canonical-only by contract and its two callers normalize first. No other production `strip` or `upper` sites were found.

**Substantive:** `tests/test_sku_inputs.py:9` checks only `node.args.args`. A function declared `def process(*, sku): return sku.strip()` or `def process(sku, /): return sku.upper()` is a SKU-taking function that normalizes locally, but the checker returns no violation for either. Include keyword-only and positional-only parameters and add positive cases for both, so the discovery check covers the class it claims (final-review §2 item 7; test-authoring §4).

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Discovery misses keyword-only and positional-only SKU parameters | Substantive | `tests/test_sku_inputs.py:9` | 7 |

The repository does not contain `scripts/comment-drift.py`; comments were inspected manually.

# Run 3

| Previous substantive finding | Status | Evidence |
| --- | --- | --- |
| Cart quantity comment is inaccurate | Declined for this scope | Ledger F3 records the user’s “Only majors” instruction. |
| Empty and whitespace-only SKUs missing | Holds | `UNKNOWN_SKUS` contains both, and each entry-point test uses it. |
| Behavioral tests placed away from their units | Holds | Cases remain in the four existing unit test classes. |
| Boolean assertion diagnostics | Holds | Assertions identify the call and input; subtests identify the case. |
| Discovery misses positional-only and keyword-only parameters | Holds | `tests/test_sku_inputs.py:8–9` includes both parameter lists, and `:48–52` tests them. |

### 1. Comments consistent with the code and with each other

None. The increment adds or changes no comments or docstrings. The prior report’s quantity-contract finding remains excluded as recorded in the ledger. No new coined term or misleading uncommented expression was found.

### 2. Claimed cases covered

`test_normalization_check_finds_keyword_and_positional_only_skus` exercises both parameter kinds named in the commit and verifies that local normalization is reported.

For the task statement, each of `CartTest`, `MatchReturnTest`, `StockTest`, and `LookupTest` has a `test_sku_input_variants` method covering canonical, lowercase, and mixed-case input; spaces, scanner newline, and combined surrounding whitespace; and the expected result or state. The cases also cover unknown, internally different, empty, and whitespace-only input. There are no test class comment claims, documented commands, or unclaimed behavior changes in the increment.

Ledger assessment: F1, F2, and B1 are supported by the production paths and behavioral tests. F3 is explicitly excluded. R1 is supported within the stated discovery check’s scope; the plan acknowledges that it cannot prove the absence of bypasses in arbitrary helpers. R2, R3, and R4 are supported by the cases, placement, and diagnostics. R5 is supported by the two new positive cases.

### 3. Boundaries, partitions, and the negative control

None. The SKU tests include empty and whitespace-only inputs, unknown and internally different SKUs, and canonical inputs as a base-green control. `test_normalization_check_ignores_other_values` supplies a non-SKU normalization control. The increment changes no persisted state, mechanism, setting, or limit.

### 3a. Level, placement, and the environment

None. The new cases exercise the checker in process beside its existing tests and need no optional service.

### 4. Names by content, not by position

None. The new test and subtests identify the parameter kinds and source content.

### 5. The failure report

None. The new equality assertion prints both operands, and the subtest reports the source that failed.

### 6. What the writer says it verified

The plan and saved output state and show a red run on the original base for the behavioral fix and discovery check. They do not state a red run on `3312055` or a mutation verdict for the two cases added by `ac9d06a`.

### 7. Siblings of the change

`local_sku_normalizations` has three call sites: the repository discovery check, its non-SKU control, and the new parameter-kind cases. The new parameter handling applies to all three through the helper.

`normalize_sku` has four production callers: `Cart.add`, `match_return`, `lookup`, and `Stock.reserve`; all pass the input SKU. `Catalog.get` accepts canonical keys, and its two callers normalize their input first. The previous report found no other production `strip` or `upper` sites.

Findings: none.

The drift script produced no output for the Python change; comments were inspected manually.
