# Plan for fixture/grouping request 1

The scope is majors. A major selects its entire defect class. The cart quantity finding is a separate minor and is excluded. The owner approved adding a check and tests, authorized proceeding without further approval, and requested no deferrals.

## C1. Normalize raw SKUs at one owner

**Rule.** Cart, returns, stock reservation, and item lookup resolve a typed or scanned SKU to the same canonical SKU regardless of letter case or surrounding whitespace, including the scanner newline. Internal whitespace and other SKU characters remain significant.

**Findings.** F1, F2, and B1. The cart and stock convert case only, and returns trims only. These are independent copies of one canonicalization decision. F3 concerns the quantity argument and has a different cause.

**Change.** Add `shop.sku.normalize_sku` and call it from `Cart.add`, `match_return`, `Stock.reserve`, and `lookup`. The function strips surrounding whitespace and converts the input to uppercase. Keep the four public signatures and their canonical storage and lookup contracts. Shape is `removes_cause`. A smaller change would complete the conversions in cart, returns, and stock while keeping lookup's correct copy. That would leave four implementations of one rule.

**Layer.** One owner, `shop.sku.normalize_sku`, at the boundary between raw input and canonical SKU keys. Requiring a canonical SKU type at the entry points would conflict with their contract to accept the raw strings that staff and scanners supply. A catalog-only change would miss return order lines, stock levels, and cart line keys.

**Cousins.** Searched `shop/`, `tests/`, and the README for SKU arguments, string case conversion, trimming, and lookup callers. `Stock.reserve` repeats the cart's incomplete conversion. `lookup` computes the correct result inline and is in the reviewed change. `Catalog.get` outside the reviewed change takes canonical keys. It performs exact lookup and is outside the raw-input rule. No other raw SKU callers were found. History contains the reviewed implementation and the base, with no separate earlier fix.

**Axes.** Entry point is cart, returns, stock, or lookup. Known SKU forms are canonical uppercase, lowercase alone, scanner newline alone, and mixed case with whitespace on both ends. The rejection cases are an unknown SKU, a SKU with internal whitespace inserted, a whitespace-only input, and a literal empty string. Cart and stock also exercise canonical identity through accumulated quantity and remaining stock.

**Tests.** Keep the existing canonical, lowercase, and scanner cases. Add `CartTest.test_add_scanned_sku` (F1), `MatchReturnTest.test_match_lowercase_sku` (F2), and `StockTest.test_reserve_scanned_sku` (B1). Add a mixed-case and whitespace case for each path, including a cart line shared with a canonical add and stock consumed under the canonical key. Add the missing canonical lookup case. Extend cart's and returns' unknown cases and add stock and lookup cases for the rejection inputs. Tests use documented string inputs and canonical records. Non-string inputs, non-canonical records, and quantity validation are outside this rule. Python's string primitives supply the case and whitespace tables, so the tests use representative forms.

**Boundary.** With only `AB-100` present, `AB -100` must not resolve to it. The rejection tests also cover a different SKU and a whitespace-only input with no canonical match.

**Check.** A standard-library AST test scans Python source under `shop/` for direct calls that trim or change case on a name spelled `sku` or ending in `_sku` outside `shop/sku.py::normalize_sku`. It reports each occurrence by file, line, and expression. For a chained conversion it reports the call directly on the SKU name. The check covers C1 and runs through unittest discovery. It compares the scan selection with an independent source inventory. A source sample that trims and uppercases a product name exercises the same primitives on a different value. The check matches this repository's direct call pattern. It does not trace aliases, indirect calls, or values through arbitrary expressions.

**Results.** The original suite passed all 12 tests at `review-head`. With the added or changed tests on that code, six behavior tests failed and the AST test reported four call sites. On the fix, all 24 tests pass with `python3 -m unittest discover -s tests -t .`. The check ran with `python3 -m unittest -v tests.test_sku_normalization` and reported `cart.py:14`, `returns.py:9`, `search.py:6`, and `stock.py:14` before, with zero diagnostics after. The product-name control passed both ways. Stock's scanner case was fixed with F1 and F2. Lookup moved under the owner and its expected results passed before and after. The canonical catalog API stayed an exact lookup. See `results/check-before.txt`, `results/check-after.txt`, `results/tests-before.txt`, and `results/tests-after.txt`.

## C3. Exercise empty SKU rejection

**Rule.** Each raw SKU entry point's rejection test exercises both an empty input and an input that becomes empty after trimming.
**Findings.** F5.
**Change.** Add the literal empty string to the four existing rejection subtests. Shape is `removes_cause` for the missing test input.
**Layer.** Each test of a public entry point owns its rejection cases because the four entry points have different results and state.
**Cousins.** Searched all four behavior test files and the canonical catalog tests. The four raw entry points share the gap. The catalog API has a canonical key contract.
**Axes.** Cart, returns, lookup, and stock. Empty input and whitespace-only input. Existing unknown and internal-space cases stay in the tests.
**Tests.** The four existing rejection methods show the literal-empty subtests with verbose subtest recording. Inject an empty-only match in a separate test process to verify these cases detect it.
**Boundary.** A known canonical input still succeeds. The existing tests exercise this on all four paths.
**Results.** With normalization patched in memory to match only the literal empty input to an existing item, all four rejection methods passed at `054184d` and all four reported the empty-SKU failure at `3e1d621`. The regular suite passed after the fix.

## C4. Verify the normalization check's source selection

**Rule.** The normalization check fails if its file selection omits a Python source under `shop/`.
**Findings.** F6.
**Change.** Compare the set selected by `Path.rglob` with the Python sources from an independent `os.walk`. Shape is `removes_cause`.
**Layer.** The source-scanning test owns its selection and already has access to the shop directory and both inventories.
**Cousins.** No other test walks the source tree. The product-name control passes source text directly and does not select files.
**Axes.** A complete inventory and an inventory that drops a Python source while keeping the others. Non-Python files are outside the scan.
**Tests.** Run the source-scanning test normally and with `Path.rglob` patched in a separate process to omit `cart.py`.
**Boundary.** The independent inventory must ignore non-Python files. Running after unittest has produced bytecode exercises that boundary.

**Results.** With `Path.rglob` patched to omit `cart.py`, the source test passed at `054184d` and reported the missing path at `c219b49`. The regular source scan and suite pass.

## Open intent question

F4 records the shared implementation's Unicode case collision. The owner has been asked which key a scan of `straße-100` should select when `STRAẞE-100` and `STRASSE-100` coexist. The committed fix uses the repository's existing uppercase conversion and still has the reproduced miss and collision.
