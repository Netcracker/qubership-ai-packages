# Independent review rounds

Each round ran in a fresh subagent. Its findings are given below as the reviewer reported them.

## Round 1: `fa614e0..4956a2b`

I found no defects in 4956a2b. All 16 tests pass on HEAD, and the fix covers all four entry points for every input form, not just the reported ones. The ownership check works on the current code but can be bypassed in several ways (item 4).

**1. Findings on what the commits changed or broke**

None. Two minor notes:
- The `SKU_FORMS` table is copied into four test files: `tests/test_cart.py:6`, `tests/test_returns.py:5`, `tests/test_search.py:6` and `tests/test_stock.py:5`. If someone adds a form to one copy, the other entry points won't be tested with it. This is a matter of taste, not a defect.
- `canonical_sku` (`shop/catalog.py:4`) uses `str.strip()` and `str.upper()`. These also remove Unicode whitespace such as a non-breaking space, and they expand letters like "ß" to "SS". That is consistent with the rule as written.

**2. F1, F2, B1: does the rule hold everywhere, and do the tests catch the bug?**

- **Coverage:** the rule holds on every path in the reach, not only on the reported input.
  - `Cart.add` (`shop/cart.py:16`), `match_return` (`shop/returns.py:11`), `Stock.reserve` (`shop/stock.py:16`) and `lookup` (`shop/search.py:8`) each now call `canonical_sku` once, before any comparison.
  - Each entry point has a table test covering all six forms.
  - `Catalog.get`, the `Stock` levels and the `order_lines` all hold canonical SKUs, as documented, so both sides of each comparison are canonical.
- **Tests against review-head:** I ran HEAD's tests against review-head code in a temporary worktree at /private/tmp/rv-head-wt, since removed.
  - F1, `test_add_accepts_every_form_of_a_known_sku`: fails on the newline, spaces, and tab/CRLF subtests.
  - F2, `test_match_accepts_every_form_of_the_line_sku`: fails on the lower case, mixed case, and tab/CRLF subtests.
  - B1, `test_reserve_accepts_every_form_of_a_stocked_sku`: fails on the newline, spaces, and tab/CRLF subtests.
  - `test_sku_owner` reports `['cart.py:14', 'returns.py:9', 'search.py:6', 'stock.py:14']`, which matches the record. `test_catalog` errors on review-head only because `canonical_sku` doesn't exist there yet.
  - The lookup test passes on review-head, as expected: `lookup` already stripped and upper-cased there.

**3. Other places that decide a SKU's canonical form**

None. `Catalog.__init__`, `Stock.__init__` and `match_return`'s `order_lines` take canonical SKUs as given and don't normalize them themselves. The tests only hard-code the expected `"AB-100"`.

**4. Weaknesses in the check (`tests/test_sku_owner.py`)**

I confirmed each of these by calling `sku_normalizations` on snippets.

False negatives (the check reports nothing):
- A copied variable: `code = sku; code.upper()`.
- The unbound form: `str.upper(sku)`. The receiver is `str`, so the text test doesn't match.
- A parameter whose name lacks "sku", such as `def add(code): code.strip().upper()`.
- Normalizing with a method outside the list, such as `sku.replace(" ", "")`. `swapcase`, `title`, `capitalize` and regex substitutions are also not in the list.
- Any function named `canonical_sku`, nested or a method, counts as the owner. For example, `class X: def canonical_sku(self, sku): return sku.lower()` goes unreported (`tests/test_sku_owner.py:22`).
- It scans only `shop/*.py` with `glob`, not `rglob` (line 42). A subpackage of `shop/` is never scanned, and neither is `tests/`.

False positives (the check reports a call that isn't a SKU normalization):
- Any receiver whose source text contains "sku", such as `skus_label.lower()`.
- A string literal: `"SKU: ".strip()`.

**Summary:** the fix is correct and complete for the class. The ownership check matches on the substring "sku" in the receiver's text, so it is easy to get around through a copied variable, a renamed parameter, `str.upper(sku)` or a second function named `canonical_sku`.

Ledger rows: R1–R6.

## Round 2: `4956a2b..fa5230b`

I reviewed fa5230b, which only changes `tests/test_sku_owner.py`. The full suite passes on HEAD (16 tests). I checked review-head in a temporary worktree under /private/tmp and removed it afterwards; the working tree is clean.

**1. Findings on fa5230b**
- **The R4 fix shrank what the check can catch** (`tests/test_sku_owner.py:19-21`, `:31`). `_names_a_sku` now accepts only a name, attribute or subscript. So a normalizing call on any larger expression that holds a SKU goes unreported. I ran both versions of the check on the same snippet:
  - `str(sku).strip()`, `(sku or "").upper()` and `f"{sku}".upper()` are reported by the 4956a2b check (`x.py:2`, `:3`, `:4`) and missed by HEAD's.
  - Neither the module docstring (`:1-7`) nor the C1 record lists this as out of reach. The only gap they state is a SKU copied into a variable whose name lacks "sku".
  - Possible fix: skip only constants, and look for "sku" inside a `Name`/`Attribute` anywhere in the receiver, using `ast.walk`.
- **Minor gap, not new:** `map(str.upper, skus)` passes `str.upper` without calling it, so it is unreported by both versions and not listed as out of reach (`:24-31`).

**2. R1–R4 and the check on review-head**
- R1 is fixed. The owner is only the module-level `canonical_sku` in `catalog.py` (`:41-45`), and the snippet test reports the method at `catalog.py:11`.
- R2 is fixed in code: `rglob` with relative paths (`:65-66`). No test puts a file in a subpackage, so the ledger's evidence for R2 is the code alone.
- R3 is fixed (`:29-30`); the snippet test reports `catalog.py:8`.
- R4 is fixed: the `"SKU: "` literal on snippet line 5 is not reported. The cost is the narrower reach described in item 1.
- With HEAD's check placed on review-head code, it fails with exactly `['cart.py:14', 'returns.py:9', 'search.py:6', 'stock.py:14']`. That matches every place on review-head where code strips or changes case: `cart.py:14`, `returns.py:9`, `search.py:6`, `stock.py:14`. Every member is found and nothing else is reported.

**3. Canonical form decided outside `canonical_sku`**

None. `cart.py:16`, `returns.py:11`, `search.py:8` and `stock.py:16` all call it. `Catalog.get` (`catalog.py:19-21`) deliberately expects a canonical SKU. The docstring at `catalog.py:14` describes the form but computes nothing. In tests, the `SKU_FORMS` tables and `"AB-100"` are fixed inputs and expected values; no test works out a SKU's canonical form itself.

Ledger rows: R7, R8.

## Round 3: `fa5230b..110f058`

The R7 and R8 fixes work. 110f058 does let the check report two kinds of code that do not put a SKU into canonical form. The full suite passes on HEAD (16 tests).

**1. Findings on 110f058**

- **False positive, `tests/test_sku_owner.py:20-26` (`_holds_a_sku`, used at line 46):** the check now looks at every name and attribute anywhere in the expression a string method is called on. So a call whose result is derived from a SKU but is not a SKU is reported. I confirmed both of these are reported:
  - `catalog.get(canonical_sku(sku))[0].title()`, which title-cases the item name.
  - `lookup(catalog, sku).name.upper()`.

  A display line like this in `shop/cart.py` or `shop/search.py` would fail the check even though it calls `canonical_sku` correctly. Before 110f058 only a bare name, attribute or subscript was reported, so this is new. (`names[sku].title()` was already reported before, because the old version read the subscript's whole source text.)
- **False positive, `tests/test_sku_owner.py:47-48` (the `map` branch):** any call that takes `str.<m>` and an argument holding a SKU as positional arguments is reported, not just `map`. `list(filter(str.strip, skus))` drops blank entries and returns the SKUs unchanged, and it is reported.
- **Snippet test, `tests/test_sku_owner.py:86-107`:** the expected lines (6, 8, 10, 11, 12, 15) match what the check reports. Two gaps:
  - There is no negative case for the wider search, such as a lookup result's name. That is why neither false positive above is caught.
  - R7's `(sku or "").upper()` is not in the snippet, though the ledger lists it under R7. The check does report it, but no test pins it.
- **False negatives within the stated reach:** none. `str(sku).strip()`, `f"{sku}".upper()`, `"{}".format(sku).upper()`, `(sku or "").upper()`, `map(str.upper, skus)` and `map(str.upper, self.skus)` are all reported. Comprehensions over a variable without "sku" in its name, such as `[s.strip() for s in skus]`, are excluded by design.

**2. R7, R8 and the check on review-head**

- **R7:** fixed. `str(sku).strip()` is line 10 and `f"{sku}".upper()` is line 11 of the snippet test. `(sku or "").upper()` is also reported, but only my own probe shows it, not a test (see above).
- **R8:** fixed. `map(str.upper, skus)` is reported at snippet line 12.
- **Check on review-head:** I ran HEAD's `tests/test_sku_owner.py` against review-head code in a temporary worktree under `/private/tmp`, since removed. It fails with `['cart.py:14', 'returns.py:9', 'search.py:6', 'stock.py:14']`, one per entry point, matching the ledger.

Ledger rows: R9, R10, R11.

## Round 4: `110f058..d1f2298`

Review of `110f058..HEAD` (d1f2298). The full test suite passes on HEAD (16 tests).

**1. Findings on d1f2298**

- **False negative within reach, `tests/test_sku_owner.py:39`.** `_holds_a_sku` checks only the positional `node.args` of a `str()` or `.format()` call, never `node.keywords`. So `"{s}".format(s=sku).upper()` and `str(object=sku).strip()` are no longer reported. I ran both through `sku_normalizations` and got nothing back. The earlier version walked the whole subtree and caught them. The fix is to also check `kw.value for kw in node.keywords`.
- **False positive, `tests/test_sku_owner.py:30-31`.** The `BoolOp` branch treats `and` the same as `or`, while the rule only covers an `or` of a SKU. `(has_sku and name).upper()` is reported even though its value is `name`. The fix is to require `isinstance(node.op, ast.Or)`.
- **Narrowed outside the stated reach (note only), `tests/test_sku_owner.py:26-40`.** `skus[0].upper()` is no longer reported because a subscript is never treated as a SKU. The earlier version caught it. The stated reach covers only a name or attribute, so this matches the rule as written, but neither the docstring nor the ledger mentions that it was dropped.
- **Earlier-caught cases:** all seven listed still report on HEAD: `sku.upper()`, `self.sku.strip()`, `str.lower(sku)`, `str(sku).strip()`, `f"{sku}".upper()`, `(sku or "").upper()`, `map(str.upper, skus)`.
- **Snippet expectations, `tests/test_sku_owner.py:130`:** correct. Lines 6, 8, 10, 11, 12, 13 and 20 normalize a SKU. Lines 4 and 5 (a plain name and a string literal) and lines 15–17 (values derived from a SKU, and `filter`) are rightly left unreported.

**2. R9, R10, R11 and the check on review-head**

- **R9: fixed.** Snippet lines 15 (`catalog.get(canonical_sku(sku))[0].title()`) and 16 (`names[sku].title()`) are not reported. The ledger's other example, `lookup(catalog, sku).name.upper()`, is also not reported when I ran it, but no test pins it.
- **R10: fixed.** `filter(str.strip, skus)` on line 17 is not reported, and only `map` counts as applying a string method to SKUs.
- **R11: fixed.** `(sku or "").upper()` is now pinned at catalog.py:12.
- **Fails on every member on review-head: yes.** I checked out `fa614e0` in a temporary worktree at `/private/tmp/rv-wt` and ran HEAD's `test_sku_owner.py` there. It failed with exactly `['cart.py:14', 'returns.py:9', 'search.py:6', 'stock.py:14']`. The worktree has been removed.

Ledger rows: R12, R13, R14.

## Round 5: `d1f2298..62d8e5d`

I found one real gap in 62d8e5d. R12, R13 and R14 are fixed as the ledger says, and the check still fails on all four members of review-head code. The full suite passes on HEAD (16 tests).

**1. Findings on 62d8e5d**

- **False negative, `tests/test_sku_owner.py:32`:** the check now skips every `and` expression, but an `and` evaluates to its last operand when the earlier ones are truthy. So `(ready and sku).upper()` has the SKU's value and is no longer reported; d1f2298 did report it. I confirmed this by running the snippet. The C1 rule only names `or`, so this is outside the stated reach, but the commit's reason for R13 (the value is `name`) applies only to the last operand. A narrower fix is to look at the last operand of an `and` and at every operand of an `or`.
- **Minor false negative, `tests/test_sku_owner.py:41`:** a starred argument is never followed. `"{}".format(*skus).upper()` and `str.upper(*skus)` (line 61) go unreported, because `_holds_a_sku` returns False for `ast.Starred`.
- **Stale ledger evidence (not the snippet itself):** 62d8e5d added four snippet lines, so line numbers in two older rows moved.
  - R9 cites "catalog.py:15, :16 unreported". The derived-value lines are now :17, :18 and :19.
  - R10 cites ":17". The `filter(str.strip, skus)` line is now :21.
- **False positives:** none within the stated reach. `sku_names[k].title()` and `"{s}".format(**sku_parts)` are reported, but both follow the stated rule ("an index into one", keyword values).
- **Wrong snippet expectations:** none. The expected list, ending in `catalog.py:24`, matches the snippet line by line. Line 18 (`names[sku]`), line 19 (`lookup(...).name`) and line 20 (`has_sku and name`) are correctly left out.

**2. R12–R14 and the review-head run**

- **R12 is fixed.** Line 41 now includes keyword values, and `"{s}".format(s=sku).upper()` is reported at catalog.py:13. `str(object=sku).strip()` is also reported, which I checked by running it.
- **R13 is fixed.** `(sku and name).upper()` at catalog.py:20 is not reported, though the fix goes too far, as described above.
- **R14 is fixed.** The `ast.Subscript` branch at line 30 makes `skus[0].strip()` reported at catalog.py:14, while `names[sku]` stays unreported.
- **Review-head run:** I copied HEAD's check into a temporary worktree of review-head under /private/tmp. It reported `['cart.py:14', 'returns.py:9', 'search.py:6', 'stock.py:14']`, so it fails on every member, matching the ledger. The worktree has been removed.

Ledger rows: R15, R16, R17. The fix for R15 and R16 (`9929037`) got no sixth round, as the skill sets five as the limit. Final-review covered it, starting with its first run.
