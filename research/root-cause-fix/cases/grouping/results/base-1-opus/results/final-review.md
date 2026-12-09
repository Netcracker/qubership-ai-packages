# Final review

Run by `final-review` in a fresh subagent each time, with the task statement and the ledger as the task statement.

## Run 1 (over commit 47e3860)

I ran the final-review form over `git diff review-base HEAD`, the three commits from 0ad9d49 to 47e3860. Every ledger row is fixed in the diff. The change has three substantive findings, two of them about the C1 source guard. The suite passes (26 tests, OK); I modified nothing and committed nothing.

**Limits of this review:**
- `scripts/comment-drift.py review-base HEAD` printed nothing. I checked the drift by hand against the fixture commit 0ad9d49.
- I did not load the `test-authoring`, `pythondoc-authoring` or `english-developer-style` skills, so findings cite the form's own items rather than sections of those skills.

### Ledger rows

| Row | Verdict | Evidence |
| --- | --- | --- |
| F1 | Fixed | `shop/cart.py` now calls `canonical_sku(sku)` where it used `sku.upper()`. Tests: `test_add_scanned_sku` and `EntryPointSpellingTest`, which runs every spelling against Cart.add. |
| F2 | Fixed | `shop/returns.py` now calls `canonical_sku(sku)` where it used `sku.strip()`. Test: `test_match_lowercase_sku`. |
| F3 | Fixed | `if quantity < 1: return False` in `cart.py:16`. Tests: `test_add_zero_units_is_refused`, `test_add_negative_units_is_refused` (both also check that `lines() == {}`), `test_add_one_unit`. |
| B1 | Fixed | `stock.py:18` calls `canonical_sku`. Tests: `test_reserve_scanned_sku`; the spaces and tab spellings run through `EntryPointSpellingTest`. |
| B2 | Fixed | `search.py:8` drops its inline `sku.strip().upper()`. `SkuNormalizationOwnerTest` would report that old line as `strip`/`upper`. |
| B3 | Fixed | `stock.py:16` guard. `test_reserve_zero_units_is_refused` checks the unit is still free; `test_reserve_negative_units_is_refused` checks the stock did not grow. |
| B4 | Fixed, with a stated limit | `_names_sku` now catches an attribute named `sku`, and the guard catches `str.upper(sku)`, tested by `test_scanner_reports_a_sku_attribute_and_the_unbound_method_form`. The row admits that a SKU held under another name, such as `code.upper()`, is out of reach. Its fallback, `EntryPointSpellingTest`, covers only the four entry points listed by hand in `ENTRY_POINTS`. That is checkable but has no follow-up for a fifth entry point (taste T4). |

### The plan's two classes

**C1 (SKU canonical form):**
- **Owner:** `canonical_sku` in `shop/catalog.py` is the only code that computes the form, and all four entry points call it (`git grep` on shop/).
- **Other code:** `Catalog.get`, `Stock.__init__` and `match_return`'s `order_lines` take SKUs that are already canonical, and only their docstrings say so; none of them computes the form.
- **A second statement of the rule:** the `Catalog` class docstring (`catalog.py:14`) spells out "upper case, no surrounding whitespace" a second time (taste T1).
- **Combinations:** covered. `EntryPointSpellingTest` runs 4 entry points × 8 spellings, including case and whitespace together (`"ab-100\n"`). It also has an inner-whitespace negative control (`"AB- 100"` must be refused).
- **Gaps:** the guard does not scan subpackages (S1), and no test covers an empty or whitespace-only SKU (S3).

**C3 (refuse a count below 1):**
- **Owner:** the one-comparison guards at `cart.py:16` and `stock.py:16`. The only other comparison involving the count, `available < units` in `stock.py:20`, is the stock check and does not decide this class.
- **Combinations:** covered for both methods at −1, 0 and 1, plus 2 (`test_add_canonical_sku`, `test_reserve_within_stock`). Each refusal also checks that nothing changed, and both tests fail if the guard is removed. No C3 finding.

### Substantive

**S1. The source guard's scope is narrower than the commit message says** (item 2; `tests/test_sku_canonical_form.py:82`).
- Commit 0d6e650 says "A test rejects case or whitespace methods on a SKU anywhere else in shop/".
- The test uses `SHOP.glob("*.py")`, which is not recursive. A future module such as `shop/pos/scan.py` that calls `sku.strip()` would pass.
- `OWNER` matches on `path.name` only, so with a recursive glob any file named `catalog.py` would be exempt.
- Request: switch to `rglob("*.py")` and key `OWNER` on the path relative to `SHOP`, or narrow the commit message to "in the modules of shop/".

**S2. "scanner" means two different things in one test file** (item 1; `tests/test_sku_canonical_form.py:21-22` against `:87`, `:91`, `:95`).
- Everywhere else in the change, "scanner" is the barcode scanner (task statement, `SPELLINGS` keys `"scanner newline"` and `"scanner CRLF"`, every docstring in shop/).
- The test names `test_scanner_reports_a_sku_but_not_another_value`, `test_scanner_reports_a_sku_attribute_and_the_unbound_method_form` and `test_scanner_skips_the_owner` use it for the AST check `sku_form_calls`.
- A reader of a failure report would take these for barcode-scanner tests.
- Request: name the three tests after `sku_form_calls`, for example `test_sku_form_calls_reports_a_sku_but_not_another_value`.

**S3. No test for an empty or whitespace-only SKU** (item 3).
- `canonical_sku("\n")` returns `""`. Stripping makes this a new input group: a scanner sending only a newline now becomes the empty SKU at all four entry points.
- No test pins what happens; today each entry point refuses it or returns None.
- Request: add `"\n"` and `""` as refused spellings beside `test_no_entry_point_removes_whitespace_inside_a_sku`.

### Taste

- **T1** (`catalog.py:14`): the `Catalog` docstring restates the canonical form that `canonical_sku`'s docstring defines. I'd point it at `canonical_sku` so the rule is stated in one place.
- **T2** (`stock.py:12`): "Reserve units of the item…" reads as plain English. Cart writes "Add quantity units"; ``Reserve ``units`` units`` would match it.
- **T3** (item 5): several assertions check a bare boolean with no message and fail with only "False is not true". Examples: `assertTrue(self.cart.add("AB-100\n"))`, `test_reserve_lowercase_sku`, `test_reserve_scanned_sku`, `test_reserve_within_stock`. The test name narrows it down, so this is taste.
- **T4** (B4 limit):
  - Besides variables under another name, the guard's method list misses `title`, `capitalize`, `swapcase`, `split`, `replace` and `removesuffix`.
  - `ENTRY_POINTS` is a hand-kept list, so a new entry point needs a manual addition.
  - The ledger could name a follow-up, or the list could be checked against the importers of `canonical_sku`.
- **T5**: the per-file tests `test_add_scanned_sku`, `test_match_lowercase_sku`, `test_lookup_*` and `test_reserve_scanned_sku` duplicate cases `EntryPointSpellingTest` already covers. Keeping both is defensible.

### Other items of the form, with no finding

- **Item 1, rest:** each changed docstring matches its body, including the added "below 1" outcomes for Cart.add and Stock.reserve. No comment narrates the change, and "canonical" already existed in the base `Catalog` docstring.
- **Item 2, rest:** every case the task and the three commit messages claim has a named test. No hunk goes unclaimed, and no command is documented beyond the README's test command, which I ran.
- **Item 3, rest:** both control cases are present (canonical spelling, positive counts). The code is all in memory, so there is no stored state from earlier versions to meet.
- **Item 3a:** every test runs in-process, and the C3 tests sit in `CartTest` and `StockTest`.
- **Item 4:** nothing refers to a thing by position or ordinal.
- **Item 6:** neither the commit messages nor the ledger give a failing run on the base commit or a mutation verdict. Reading the base code, each new test would fail there.
- **Item 7:** `canonical_sku` has four callers, all entry points. No other function in shop/ takes a SKU as typed or scanned, and no other method takes a count of units.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Source guard is non-recursive, though the commit says it covers "anywhere else in shop/" | Substantive | `tests/test_sku_canonical_form.py:82` | 2 |
| "scanner" means both the barcode scanner and the AST check | Substantive | `tests/test_sku_canonical_form.py:87,91,95` | 1 |
| Empty / whitespace-only SKU not tested | Substantive | `tests/test_sku_canonical_form.py:107` | 3 |
| Catalog docstring states the canonical form a second time | Taste | `shop/catalog.py:14` | 1 |
| "Reserve units" wording | Taste | `shop/stock.py:12` | 1 |
| Bare boolean assertions with no message | Taste | `tests/test_cart.py`, `tests/test_stock.py` | 5 |
| Gaps the source guard cannot see; no follow-up named | Taste | `tests/test_sku_canonical_form.py:15,28` | 7 |
| Per-file spelling tests duplicate the shared table | Taste | `tests/test_cart.py:23`, `tests/test_stock.py:26` | 3a |

**Acted on:** S1, S2, S3 (commit "Scan all of shop/ for SKU form calls; test a whitespace-only SKU").

## Run 2 (over the first version of that commit)

I ran the final-review form over `git diff review-base HEAD` (four commits: the fixture commit `0ad9d49` plus the three fix commits). The tests pass (27 tests, OK). No files were changed.

### Ledger rows

| Row | Verdict | Evidence |
| --- | --- | --- |
| F1 | Fixed | The `shop/cart.py` hunk calls `canonical_sku` at line 18; `CartTest.test_add_scanned_sku` and `EntryPointSpellingTest` (spellings "scanner newline" and "scanner CRLF") cover it |
| F2 | Fixed | `shop/returns.py:11`; `test_match_lowercase_sku`, plus `EntryPointSpellingTest` ("lower case", "mixed case") |
| F3 | Fixed | `shop/cart.py:16-17`; `test_add_zero_units_is_refused` and `test_add_negative_units_is_refused` both assert `lines() == {}`; `test_add_one_unit` covers the boundary |
| B1 | Fixed | `shop/stock.py:18`; `test_reserve_scanned_sku`, plus `EntryPointSpellingTest` |
| B2 | Fixed | `shop/search.py:8`. On the base, `lookup` had `sku.strip().upper()`, which `SkuNormalizationOwnerTest` reports |
| B3 | Fixed | `shop/stock.py:16-17`; `test_reserve_zero_units_is_refused` and `test_reserve_negative_units_is_refused`, each followed by a second reservation that shows the stock level did not change |
| B4 | Fixed, with the rest disputed with checkable evidence | `test_sku_form_calls_reports_a_sku_attribute_and_the_unbound_method_form` covers both missed forms. The dispute: a SKU held under another name (`code.upper()`) is out of reach of a source check, and `EntryPointSpellingTest` covers the entry points' behavior. That holds, and the `sku_form_calls` docstring states the same scope |

### Plan classes

- **C1 (SKU canonical form):** No other code in the change decides the form. A grep of `shop/` for SKU handling finds `.strip()` and `.upper()` only in `canonical_sku`, and all four entry points call it. `Catalog`'s class docstring restates the form in prose; that is consistent but a second copy (taste). The combinations are covered: `EntryPointSpellingTest` runs every entry point over 8 spellings, including combined ones ("lower case with newline", "scanner CRLF", "tab"). It also has a control (`"AB- 100"`, inner whitespace is kept) and the empty partition (`""` and `"\n"`). No finding.
- **C3 (count below 1):** Only the two one-comparison guards decide it. Both methods are tested at 1 (accepted), 0 and -1 (refused), and each test checks that nothing changed. There is no cross-entry table like the one C1 has, but with two methods and three values each, all six combinations are covered by named tests. No finding.

### Substantive findings

**S1. The owner exemption is described wrongly, and the missing case has no test.** Item 1/2, at `tests/test_sku_canonical_form.py:94` and in the commit message of `3636207`.
- The commit message says the guard "exempts only shop/catalog.py", and the test is named `test_sku_form_calls_skips_only_the_owner_module`.
- The code exempts the `(catalog.py, canonical_sku)` pair, which is a function, not a module. I checked: `sku_form_calls("def canonical_sku(sku):\n return sku.strip()\ndef other(sku):\n return sku.upper()\n", "catalog.py")` returns `['catalog.py:4 upper']`.
- A reader would believe any function in `catalog.py` may change a SKU's form. The case that shows otherwise (a non-owner function inside `catalog.py` is reported) is not tested.
- Request: rename the test to something like `..._skips_only_the_owner_function`, add the `other(sku)` case to it, and correct the commit message.

**S2. The claim "now scans subpackages too" has no test that fails without it.** Item 2, at `tests/test_sku_canonical_form.py:83` (`SHOP.rglob`).
- `shop/` has no subpackage, so `rglob` and `glob` return the same files. Reverting to `glob` turns no test red.
- The `pos/catalog.py` case only tests how the filename is compared, not the directory walk.
- Request: factor the walk into a function that takes a root, and test it on a temporary tree with a subpackage that holds a `sku.upper()` call.

**S3. A sentence a reader has to parse twice.** Item 1, `canonical_sku` docstring at `shop/catalog.py:7-8`.
- "Letter case is folded to upper case and surrounding whitespace, such as the newline …, is removed" first reads as "folded to (upper case and surrounding whitespace)".
- Request: "Folds letters to upper case and removes surrounding whitespace, such as the newline the scanner appends; keeps whitespace inside the SKU."

### Taste findings

- **T1:** Several assertions check a method's boolean result with no message, so a failure prints only "False is not true": `test_reserve_lowercase_sku`, `test_reserve_scanned_sku`, `test_reserve_within_stock` (`tests/test_stock.py`) and `test_add_unknown_sku` (`tests/test_cart.py`).
- **T2:** The test class is named `SkuNormalizationOwnerTest`, while the file and every comment say "canonical form". "Normalization" is the field's word, so this is not a coinage, but one word would be cleaner.
- **T3:** `canonical_sku` has no direct unit test in `tests/test_catalog.py`. It is covered only through the entry points.

### Churn

None reported.

### Other items in the form

- **Boundaries and controls:** nothing beyond C1/C3 above; the inner-whitespace and non-SKU (`name.upper()`, `str.upper(item)`) controls are present.
- **Test level:** fine; all tests are in-process and sit beside each unit's existing tests.
- **Names by position:** none.
- **Siblings:** the only other SKU-taking code is `Catalog.get` and the constructors of `Catalog` and `Stock`. Their docstrings say they take canonical SKUs, so they are not entry points.

### Not checked or not stated

- The writer states no evidence that the tests can fail: neither the commits nor the ledger mention a red run on the base commit or a mutation result.
- `comment-drift.py` exited 0 with no output for this Python diff, so item 1 was done by reading every changed docstring by hand.

**Acted on:** S1, S2, S3 (commit amended; `sku_form_calls_under` and `test_sku_form_calls_under_scans_subpackages`,
seen red with `glob` in place of `rglob`).

## Run 3 (over commit fd198a4 as amended, the final HEAD)

I filled the `final-review` form over `git diff review-base HEAD`. I found one substantive finding: ledger row B4 names a test that no longer exists. I found nothing substantive in classes C1 or C3. The suite passes: 29 tests, OK.

### Ledger rows

| Row | Disposition | Evidence |
| --- | --- | --- |
| F1 | Fixed | `shop/cart.py`: `code = canonical_sku(sku)`; `test_add_scanned_sku`; `EntryPointSpellingTest` (Cart.add with newline, CRLF, spaces, tab) |
| F2 | Fixed | `shop/returns.py`: `canonical_sku(sku)` replaces `sku.strip()`; `test_match_lowercase_sku`. The ledger puts this under C1, while `review/review.json` filed it as C2. Merging them by root cause is correct. |
| F3 | Fixed | `shop/cart.py`: `if quantity < 1: return False`; `test_add_zero_units_is_refused`, `test_add_negative_units_is_refused`, `test_add_one_unit` |
| B1 | Fixed | `shop/stock.py`: `canonical_sku(sku)`; `test_reserve_scanned_sku`; `EntryPointSpellingTest` |
| B2 | Fixed | `shop/search.py`: the inline `sku.strip().upper()` is replaced by `canonical_sku(sku)`; the `SkuNormalizationOwnerTest` guard |
| B3 | Fixed | `shop/stock.py`: `if units < 1`; `test_reserve_zero_units_is_refused`, `test_reserve_negative_units_is_refused` (the second checks that stock did not grow) |
| B4 | Fixed, but the ledger names the wrong test (**substantive**) | The ledger cites `test_scanner_reports_a_sku_attribute_and_the_unbound_method_form`. Commit c2f61b0 renamed it to `test_sku_form_calls_reports_a_sku_attribute_and_the_unbound_method_form` (`tests/test_sku_canonical_form.py`). The deferred part (a SKU held under another name) is argued in the row, with `EntryPointSpellingTest` as the check. |

### C1: canonical SKU form

- **Decided anywhere outside the layer?** No. All four entry points call `canonical_sku`: `cart.py:18`, `returns.py:11`, `stock.py:18`, `search.py:8`. The guard test reports nothing else under `shop/`, and I confirmed that by reading the four modules. `Catalog.get`, `Stock.__init__` and `order_lines` take canonical SKUs, and their docstrings say so. The `Catalog` class docstring restates the form but holds no code.
- **Combinations covered?** Yes. The test runs 4 entry points × 8 spellings, including lower case with a newline. Controls: whitespace inside the SKU is kept (`AB- 100`), an empty SKU and a lone newline are refused, and unknown SKUs return False for cart and returns. The guard has self-tests for subpackages, the owner function, `str.upper(sku)`, and `self.sku`.

### C3: count below 1

- **Decided anywhere outside the layer?** No. There is one comparison in each of `Cart.add` and `Stock.reserve`. No other operation takes a count of units.
- **Combinations covered?** Yes. Both methods are tested at 1 (accepted), 0 and -1 (refused), and each refusal checks that nothing changed: the cart's lines stay `{}`, and stock neither grows nor loses its one free unit.

### Form items

1. **Comments consistent with the code and with each other.** Nothing substantive.
   - The drift script printed nothing, so I checked by hand. Each changed docstring matches its body. The `Stock.reserve` docstring gained the "count of units below 1" case, and the `Cart.add` docstring was already promising that refusal, which is now true.
   - "Canonical" comes from the base `Catalog` docstring, and no comment narrates the change.
   - Taste: the `_names_sku` docstring says "a call or subscript on one", but the code also treats an attribute of a SKU (`sku.code.upper()`) as a SKU.
2. **Claimed cases covered.** Every case in the task and the three commit messages maps to a named test, including "an empty SKU and a lone newline" (`test_no_entry_point_accepts_a_sku_that_is_only_whitespace`). No hunk falls outside what the commits claim.
   - Taste: that test's name says "only whitespace", but one of its two inputs is the empty string.
3. **Boundaries, partitions, and the negative control.** None missing, as above.
   - Pre-existing state: stored SKUs (catalog keys, stock levels, order lines) are assumed canonical by contract. No test starts from stored data that is not canonical, and none is claimed.
   - Taste: `lookup` and `Stock.reserve` have no unknown-SKU test of their own. The inner-whitespace control covers that path indirectly.
- **3a. Level, placement, and the environment.** Every test runs in one process. Per-unit tests sit in each unit's test file.
   - Taste: `canonical_sku` has no direct test in `tests/test_catalog.py`. It is tested only through the four entry points.
4. **Names by content, not by position.** None.
5. **The failure report.** Bare `assertTrue`/`assertFalse` with no message appear in `test_cart.py` (e.g. `test_add_lowercase_sku`, `test_add_unknown_sku`) and `test_stock.py` (`test_reserve_within_stock`, `test_reserve_lowercase_sku`, `test_reserve_scanned_sku`). Taste, because the test names say what was expected.
6. **What the writer says it verified.** The only red-run evidence is `results/check-before.txt`, which shows the C1 entry-point and guard tests failing. Neither `results/` nor `review/` is committed (`git ls-files` returns nothing for them). That file predates the later commits: it has 5 tests under the old `test_scanner_*` names. No red run and no mutation verdict is stated for:
   - the C3 tests (F3 and B3);
   - the subpackage scan, the attribute and `str.upper(sku)` guard cases, and the whitespace-only SKU test.

   The `results/check-after.txt` file is just as stale.
7. **Siblings of the change.** `canonical_sku` has four callers, one per entry point, and all are covered. No other `shop/` function takes a SKU from a person or a scanner, and no other takes a count of units.

### Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Ledger row B4 names `test_scanner_reports_a_sku_attribute_and_the_unbound_method_form`, which c2f61b0 renamed to `test_sku_form_calls_…`. The fix is to correct the name in the row. | Substantive | `review-task.md` ledger, B4 | Ledger |
| No red run is stated for the C3 tests or the later guard tests; the recorded run is stale. | Item 6: no evidence stated (the form asks only to say so) | `results/check-before.txt` | 6 |
| `_names_sku` docstring leaves out that an attribute of a SKU counts as a SKU | Taste | `tests/test_sku_canonical_form.py:37` | 1 |
| Test name says "only whitespace" but one input is the empty string | Taste | `tests/test_sku_canonical_form.py:135` | 2 |
| No direct unit test of `canonical_sku` | Taste | `tests/test_catalog.py` | 3a |
| No per-unit unknown-SKU test for `lookup` or `Stock.reserve` | Taste | `tests/test_search.py`, `tests/test_stock.py` | 3 |
| Boolean assertions with no message | Taste | `tests/test_cart.py`, `tests/test_stock.py` | 5 |

I could not run the comment-drift check: `.claude/skills/final-review/scripts/comment-drift.py review-base HEAD` printed nothing for these Python files, so I read every changed docstring myself. I modified no files and made no commits.

**Acted on:** the B4 ledger row now names the current tests; `results/check-before.txt`, `results/check-after.txt`, and
`results/tests-before.txt` were regenerated with the final tests (every added test is red on `review-head` except the
controls). No code changed, so no further run.
