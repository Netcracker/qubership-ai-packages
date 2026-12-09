# Independent review

Reviewer: a fresh general-purpose subagent (cross-review is not installed). It got the diff against `review-base`,
the task file (task statement and ledger), and read access to the checkout. It got nothing from the plan.

## Round 1

No major defects. The fixes route all four entry points through `canonical_sku`, and the full suite passes (20 tests). I found two minor test gaps.

### 1. Findings

**a. minor: `tests/test_search.py` (whole file, unchanged by the fix)**
- **Claim:** item lookup is one of the four entry points the task names. It now goes through `canonical_sku` (`shop/search.py:8`), but it is the only one that did not get the typed-or-scanned table test. Its tests still cover just `"ab-100"` and `"AB-100\n"`.
- **Input:** leading whitespace (`" AB-100"`), `"AB-100\r\n"`, and mixed `" ab-100\n"` are never checked for lookup. If `shop/search.py:8` went back to `sku.rstrip().upper()`, the lookup tests would still pass.
- **Caveat:** the AST guard would catch that particular revert, because `rstrip` is on its list. A lookup test still pins the behaviour, not just how it is written. The cart, returns and stock tests were all extended with the same six inputs.

**b. minor: `tests/test_sku_canonical_form.py:1-4`, `:24`, `:37-38`**
- **Claim:** the module docstring says every SKU reaches its canonical form through `canonical_sku`. The check only flags a case or whitespace call when the root of the expression is a plain variable whose name contains "sku". It misses normalizing done some other way. I ran each of these through `sku_normalizations` and it returned `[]` for all of them:
  - `code = sku` then `code.upper()`
  - `self.sku.strip()` (the root is `self`)
  - `str.upper(sku)` (the root is `str`)
  - `sku[0:].upper()` (a slice ends the root walk, so no name is found)
- **Effect:** none of these occur in `shop/` today, so nothing is broken now. But the docstring promises more than the check enforces. Either the check should cover these forms, or the docstring should say it matches by variable name.

Nothing else is wrong. Every changed docstring matches its code; the only one that doesn't is the "quantity below 1" sentence in `Cart.add`, which is F3 and excluded.

### 2. Ledger rows marked `fixed`

All three are fixed at the cause, not only where they were reported. The cause was that each entry point computed the canonical form itself, in different ways:
- cart and stock upper-cased but did not strip
- returns stripped but did not upper-case
- search did both

**What the fix does for the whole class:**
- It adds a single owner, `canonical_sku` in `shop/catalog.py:4`, next to the `Catalog` docstring that defines the canonical form.
- All four entry points now call it: cart line 16, returns line 11, stock line 16, and search line 8. Search was not in the ledger but was moved too, so no copy of the rule is left anywhere.
- A structural test, `test_only_canonical_sku_changes_the_case_or_whitespace_of_a_sku`, fails if any module in `shop/` normalizes a SKU itself. It has a negative control. The name-matching limits in finding 1b apply to it.

**Each row:**
- **F1 (Cart.add, scanner newline):** fixed at the cause. `CartTest.test_add_sku_as_typed_or_scanned` covers case, `\n`, `\r\n`, and whitespace on both sides. `test_add_sku_with_whitespace_inside_is_unknown` checks that whitespace inside a SKU is kept.
- **F2 (match_return, lower case):** fixed at the cause. The same shared function replaced the strip-only code. `MatchReturnTest.test_match_sku_as_typed_or_scanned` covers it.
- **B1 (Stock.reserve, scanner newline):** fixed at the cause. `StockTest.test_reserve_sku_as_typed_or_scanned` also checks that the reservation was taken from the canonical `"AB-100"` entry, by trying to reserve `"AB-100"` again and expecting it to fail.

Some tests from the original commit now overlap the new table tests: `test_add_lowercase_sku`, `test_match_scanned_sku` and `test_reserve_lowercase_sku`. They are harmless and I did not count them as defects.

## Disposition

Round 1's findings are R1 and R2 in the ledger. Both join C1 and are fixed. R1 adds a test and R2 corrects a docstring.
Neither fix changes behavior, so round 1 is the last round.
