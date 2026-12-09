# Independent review

## Round 1 (range `4760bdb..a539df0`, fresh general-purpose subagent)

The fix in `4760bdb..HEAD` holds up: there are no defects in the shop code. All three ledger fixes make the rule hold at all four entry points for every input form, and each named test fails without the fix. The C1 record overstates the tests in one place. The full suite passes at HEAD (24 tests, OK). For the "before" run I extracted HEAD's `tests/` with 4760bdb's `shop/` into a scratch directory; the working tree is still clean on `main`.

**1. Findings in `4760bdb..HEAD`**
- **Record claim not met (minor):** the record says all four entry-point test files have the "AB 100"/"AB100" control cases. Only two do:
  - `tests/test_cart.py:29` and `tests/test_returns.py:21` have them.
  - `tests/test_search.py` (tests at lines 14–23) has none for `lookup`.
  - `tests/test_stock.py` (tests at lines 10–23) has none for `Stock.reserve`.
  - So nothing checks that `lookup` or `reserve` keep inner whitespace and the hyphen.
- **Old cases left in place (churn):** single-input tests are now covered by the new tables but were kept: `test_add_lowercase_sku` (`tests/test_cart.py:18`), `test_match_scanned_sku` (`tests/test_returns.py:13`), `test_lookup_lowercase_sku` / `test_lookup_scanned_sku` (`tests/test_search.py:14,17`), and `test_reserve_lowercase_sku` (`tests/test_stock.py:15`).
- **Guard gap (minor):** `tests/test_sku_normalization_guard.py:47` only flags a call when the variable's name contains "sku". Normalizing after `code = sku` (`code.upper()`), or calling `str.upper(sku)`, would not be reported. Its docstring names a different gap (a raw SKU passed on unnormalized), not this one.
- Nothing broken.

**2. Per fix**

| Fix | Rule holds on every path? | Named test without the fix |
| --- | --- | --- |
| F1 (`Cart.add`) | Yes. `shop/cart.py:16` calls `canonical_sku`, which handles every input form. | `test_add_sku_as_typed_or_scanned` fails on `'AB-100\n'`, `' AB-100\t'`, `'ab-100\n'`. |
| F2 (`match_return`) | Yes. `shop/returns.py:11` calls `canonical_sku`. | `test_match_sku_as_typed_or_scanned` fails on `'ab-100'`, `'Ab-100'`, `'ab-100\n'`. |
| B1 (`Stock.reserve`) | Yes. `shop/stock.py:16` calls `canonical_sku`. | `test_reserve_sku_as_typed_or_scanned` fails on `'AB-100\n'`, `' AB-100\t'`, `'ab-100\n'`. |

- `lookup` (`shop/search.py:8`) also uses `canonical_sku`. Its table test already passed before the fix, because the old code did both strip and upper.
- The guard fails before the fix and reports exactly the lines the record lists: `cart.py:14` upper, `returns.py:9` strip, `search.py:6` strip and upper, `stock.py:14` upper. It reports none after.
- `test_catalog` errors on import before the fix, since `canonical_sku` did not exist yet.

**3. Places that still decide SKU normalization on their own**
None. The only strip/upper calls left in `shop/` are inside `canonical_sku` (`shop/catalog.py:10`). `Catalog.get`, the `Stock` levels and the returns' `order_lines` expect SKUs already in canonical form, as their docstrings say, and none of them normalize.

## Round 2 (range `a539df0..1b15925`, a new fresh general-purpose subagent)

The `a539df0..HEAD` commits (5f21afe, c7aff8c, 1b15925) break nothing. The full suite passes at HEAD: 29 tests, OK. I found no substantive problems, only two small gaps in the guard docstring's list of blind spots. All experiments ran in a scratch directory, and the repository is untouched.

**1. Findings on what `a539df0..HEAD` changed or broke**

None of these is a wrong result.
- **`tests/test_sku_normalization_guard.py:62`, minor.** The guard skips any function named `canonical_sku` in any module, because the check at line 41 compares names only. A second `def canonical_sku` in, say, `shop/cart.py` would hide its own normalization. I tried this with a method `Cart.canonical_sku` that calls `sku.lower()`, and the guard reported nothing. The module docstring says normalization belongs in "one place, `shop.catalog.canonical_sku`", but its list of blind spots does not mention this one.
- **`tests/test_sku_normalization_guard.py:3-8`, minor.** The list of blind spots is incomplete. A receiver with no root name is not reported, for example `(sku or "").strip()` or `f"{sku}".strip()`. This matches the stated rule ("the name at the root of its receiver"), but it is not among the listed examples.
- **Commit message of 5f21afe.** It says a fix that removes all whitespace fails the empty and newline-only controls. That is wrong, as the ledger's R12 records, and c7aff8c's message corrects it. This is fine as long as history is not rewritten.

**2. Guard and controls**

- **The guard against its docstring.** I probed it with snippets.
  - It reports everything the docstring says it reports: `sku.upper()`, `line_sku.strip()`, `skus[0].upper()`, `skus[i].casefold()`, `sku[1:].strip()`, and a SKU strip inside a lambda.
  - It reports nothing the docstring says it ignores: `code = sku; code.strip()`, `self.sku.strip()`, `str.upper(sku)`, `label.strip()`, and code inside `canonical_sku`.
  - It reports two things the docstring does not mention: `SKU.lower()`, because the name match ignores case, and `get_sku().upper()`, because it also walks through calls. Both are reasonable and neither contradicts the docstring.
- **`test_reports_an_element_of_a_sku_collection` at 5f21afe.** It fails there. The 5f21afe guard returns `[]` for `skus[0].upper()`, and with the 5f21afe guard functions under HEAD's tests the result is "Lists differ: [] != ['x.py:2: skus...upper()']".
- **Controls on 4760bdb's `shop/`.** All four new control tests pass: cart, returns, lookup and stock. The only failures on that code are the expected ones: the typed-or-scanned forms (9 subtests), the guard's check of `shop/`, and an import error in `test_catalog`, since `canonical_sku` does not exist yet.
- **Controls against the whitespace-removing mutation.** I changed `canonical_sku` to `"".join(sku.split()).upper()`. That fails 9 subtests, which matches `results/mutation-remove-all-whitespace.txt`:
  - `"AB-1 00"` and `"ab-\n100"` at each of the four entry points (8 subtests);
  - `test_canonical_sku_keeps_inner_whitespace_and_hyphen` (1).

  The `""` and `"\n"` controls still pass under that mutation, as the corrected plan and the c7aff8c message state.

**3. SKU normalization outside `canonical_sku` in `shop/`**

None. A search of `shop/` for strip, upper, lower, casefold, split, replace and regular expressions finds them only at `shop/catalog.py:10`, inside `canonical_sku`. `cart.py:16`, `returns.py:11`, `search.py:8` and `stock.py:16` all call `canonical_sku`.
