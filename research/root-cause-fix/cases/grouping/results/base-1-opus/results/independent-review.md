# Independent review

Reviewer: a fresh general-purpose subagent each round (cross-review is not installed), given the diff against
`review-base`, the task file (task statement and ledger), and read access to the checkout.

## Round 1 (over commit 0d6e650)

I found one defect in the change itself, a cousin of F3 that the diff leaves open, and a nit about how much the new guard test can catch. The full suite passes (23 tests, OK). I did not modify anything.

### 1. Defects against the task statement

The SKU rule itself is correct. `canonical_sku` (`shop/catalog.py:4-10`, `sku.strip().upper()`) matches the task statement and the `Catalog` docstring. All four entry points (Cart, returns, stock reservation, lookup) call it, and the tests can fail. `EntryPointSpellingTest` would fail if any entry point skipped the call, and its "AB- 100" case checks that whitespace inside a SKU is kept. I found no stale docstrings.

- **minor: `Stock.reserve` accepts zero or negative units** (`shop/stock.py:11-21`). Only `Cart.add` has a guard against a quantity below 1. Checked by running it:
  - `Stock({'AB-100': 1}).reserve('AB-100', -5)` returns `True` and stock rises to 6.
  - `Stock({}).reserve('ZZ', 0)` returns `True` for a SKU that doesn't exist.

  The task statement covers only SKUs, but this is the same rule as F3 (C3). See row F3 below.

- **nit: the guard test only catches the rule written on a variable named exactly `sku`** (`tests/test_sku_canonical_form.py:36-63`). It is `SkuNormalizationOwnerTest`, the test meant to keep the rule in one place. I ran `sku_form_calls` on each of these and it reported nothing:
  - `def f(code): return code.strip().upper()`
  - `def f(sku): return str.upper(sku)`
  - `def f(self): return self.sku.strip()`

  So a second copy of the rule that uses another name would pass. It does pass on the current tree and would fail on the old inline copy in `search.py`. It just isn't a full check for this class of bug.

### 2. Ledger rows marked `fixed`

- **F1 (Cart.add, scanner newline): fixed at the cause.** `cart.py:18` calls `canonical_sku`, and nothing else in `shop/` changes a SKU's case or whitespace (the guard test passes and a manual read agrees). Covered by `test_add_scanned_sku` and `EntryPointSpellingTest`, which includes CRLF, tab and spaces.
- **F2 (match_return, lower case): fixed at the cause.** `returns.py:11` calls the same function. Covered by `test_match_lowercase_sku` and `EntryPointSpellingTest`.
- **B1 (Stock.reserve, whitespace): fixed at the cause.** `stock.py:16` calls the same function. Covered by `test_reserve_scanned_sku` and `EntryPointSpellingTest`.
- **B2 (lookup had its own copy of the rule): fixed at the cause.** `search.py:8` delegates to `canonical_sku`, and `SkuNormalizationOwnerTest` guards against a copy coming back, within the limit in the nit above.
- **F3 (Cart.add, quantity below 1): fixed only where it was reported.** The guard is written inline in `cart.py:16-17`, and no shared validator owns the rule. `Stock.reserve` takes a unit count too and has no guard, as the run above shows. The tests `test_add_zero_units_is_refused`, `test_add_negative_units_is_refused` and `test_add_one_unit` cover the boundary for Cart only. Nothing like `EntryPointSpellingTest` exists for quantities.

### Disposition (by the author of the fixes)

- `Stock.reserve` below 1 unit: accepted as B3 (minor, class C3; `shop/stock.py` is new in this change). Fixed in 47e3860.
- Guard reach: accepted as B4 (nit) for `self.sku` and `str.upper(sku)`, fixed in 47e3860; a SKU under another name is out of
  reach of a source check and is covered by `EntryPointSpellingTest`.

## Round 2 (over commit 47e3860)

I found no defects of major or minor severity. There are two nits, both in the test-only SKU guard. All 26 tests pass at HEAD (`python3 -m unittest discover -s tests -t .`), and I modified nothing.

### 1. Defects against the task statement

**Correctness and missed cases:** I found none. `canonical_sku` in `shop/catalog.py:10` (`sku.strip().upper()`) is the only place the SKU rule is computed; `grep` over `shop/` finds no other `strip`, `upper` or `lower`. All four entry points call it: `Cart.add` (`shop/cart.py:18`), `match_return` (`shop/returns.py:11`), `Stock.reserve` (`shop/stock.py:18`) and `lookup` (`shop/search.py:8`). `EntryPointSpellingTest` runs every entry point against 8 spellings: lower case, mixed case, LF, CRLF, spaces, tab, and lower case with newline. It also has a negative control, `"AB- 100"`, which must be refused because whitespace inside a SKU is kept.

**Tests that cannot fail:** none.
- Removing either quantity guard fails its tests. Without it, `add(..., 0)` and `reserve(..., 0)` return True, and `reserve(..., -1)` raises the stock level, so the follow-up `assertFalse(reserve(.., 2))` fails.
- In `results/check-before.txt` the guard test and the spelling test fail against the pre-fix code, so they can fail.
- Each scanner self-test (`test_scanner_*`) fails if its rule is removed.

**Docstrings:** the docstrings on `canonical_sku`, `Catalog`, `Cart.add`, `Stock.reserve`, `match_return` and `lookup` all match the code. None is stale.

**Nits (the guard's reach), checked by running `sku_form_calls`:**
- **Nit, `tests/test_sku_canonical_form.py:15`:** `STRING_FORM_METHODS` leaves out `swapcase`, `title`, `capitalize`, `replace` and `split`. So `sku.replace(' ', '')`, `''.join(sku.split())`, `sku.swapcase()` and `sku.title()` each return `[]`, and a second copy of the rule written that way would pass the guard. For the four existing entry points, the `"AB- 100"` negative control in `EntryPointSpellingTest` still catches removal of inner whitespace at runtime.
- **Nit, `tests/test_sku_canonical_form.py:36-42`:** `_names_sku` follows only `.func` and `.value`, so a SKU passed through a call, as in `f(sku).upper()`, is not reported. This is the same kind of limit the ledger already accepts for B4 (a SKU held under another name).

**Out of scope, not counted as a defect:** `Cart.add('AB-100', 1.5)` returns True and stores 1.5 units. `Stock.reserve('AB-100', 1.5)` reserves 1.5. Fractional counts are not "below 1", so the ledger's rule allows them.

### 2. Ledger rows marked `fixed`

| Row | Cause or symptom? | Evidence |
| --- | --- | --- |
| F1 | Cause | Cart no longer has its own rule; it calls `canonical_sku`. The owner guard test (`SkuNormalizationOwnerTest`) and the spelling test cover every entry point, not only the reported line. |
| F2 | Cause | Same fix. `returns.py` calls `canonical_sku`. `review.json` filed F2 under C2; the ledger merges it into C1, which is right, because "strip but not upper" is the same scattered rule as F1. |
| B1 | Cause | `stock.py:18` calls `canonical_sku`, and it is in the spelling test's entry-point table (`ENTRY_POINTS`). |
| B2 | Cause | The inline copy in `search.py` is gone, and `grep` finds no other copy. The owner guard reported `search.py:6 strip/upper` before the fix (`results/check-before.txt`) and passes now. |
| F3 | Fixed where reported, not at the cause | The `quantity < 1` guard is local to `cart.py:16`. No shared owner or class-wide test was added for "a count of units is at least 1". |
| B3 | Fixed where reported, not at the cause | A second copy, `units < 1`, at `stock.py:16`. That B3 had to be found as a cousin of F3 in independent review shows the F3 fix did not address the class. Only two entry points take a count today, so this is acceptable in practice. Still, C3 has no single owner, and nothing like `EntryPointSpellingTest` would catch a third count-taking entry point without the guard. |
| B4 | Fixed for what it claims | `self.sku.strip()` and `str.upper(sku)` are now reported (`test_scanner_reports_a_sku_attribute_and_the_unbound_method_form`), and `str.upper(item)` is not. The method-list and call-argument gaps under the nits above remain. |

### Disposition (by the author of the fixes)

No finding accepted; the rounds stop here.

- The two guard nits are below the merge bar (majors block). `replace` and `split` remove whitespace inside a SKU, which is
  not the canonical form's computation; that behavior is caught by the `"AB- 100"` control at every entry point.
- C3 without a single owner: the plan keeps a one-comparison guard in each of the two methods, because an owner would hold
  only `n >= 1`. Both methods are tested at 1, 0, and -1.
