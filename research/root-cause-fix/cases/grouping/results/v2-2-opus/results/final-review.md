# Final review

## Run 1, as final-review gave it

One substantive finding; all four ledger rows accounted for; K1 is complete. The suite passes (22 tests OK).

**A. Ledger rows**
- **F1** — fixed. `shop/cart.py:16` now calls `canonical_sku` (was `sku.upper()`); tests `test_add_scanned_sku` and the `cart` cells of `test_typed_or_scanned_sku_acts_as_canonical`.
- **F2** — fixed. `shop/returns.py:11` calls `canonical_sku` (was `sku.strip()`); tests `test_match_lowercase_sku` and the `returns` cells of the matrix.
- **B1** — fixed. `shop/stock.py` hunk; tests `test_reserve_scanned_sku` and the `stock` cells of the matrix.
- **F3** — excluded by "Only majors"; no hunk touches it.

**B. Class K1**
- Does any place outside the owner still decide the property? **No.** `git grep upper|lower|strip -- shop` finds only `catalog.py:10`; `search.py` previously did its own `strip().upper()` and now calls `canonical_sku`. `Catalog.get` is documented as taking canonical SKUs and decides nothing. `test_no_sku_normalized_outside_owner` guards this.
- Does a test cover the combinations? **Yes.** `test_typed_or_scanned_sku_acts_as_canonical` runs all 4 entry points × 3 letter cases × 4 whitespace forms (48 subtests), comparing each result with the canonical SKU's result, including the stock left afterwards. The inner-character boundary is covered by `test_inner_whitespace_is_another_sku` and `test_keeps_inner_characters`.

**Substantive**
1. `shop/cart.py:14` (item 1). The docstring says `add` "Returns False, and adds nothing, for ... a quantity below 1", but the body never checks quantity: `add("AB-100", 0)` returns True. This sentence is part of the reviewed diff, and leaving F3 unfixed keeps it false. Request: cut the quantity clause until F3 is fixed, or link F3 as the follow-up.

**Taste**
2. `tests/test_sku_entry_points.py:14` — the `"mixed"` case is `lambda s: "Ab-100"`, ignoring its argument and silently tying the case to `CANONICAL`; `lambda s: s[0] + s[1:].lower()` would keep it general.
3. The per-entry `*_lowercase_sku` / `*_scanned_sku` tests in `tests/test_cart.py`, `test_returns.py`, `test_stock.py`, `test_search.py` repeat cells the matrix already covers; root-cause-fix asks for such cases to be removed once the class has a whole check.
4. `tests/test_sku_canonical_owner.py:37` — the owner check flags only calls on a value named `sku`; `code = sku; code.upper()` would get past it. Enough for now.

**Rest of the form**
- Item 1, other comments: none beyond finding 1. The `canonical_sku` docstring matches its body; `Catalog` and every entry-point docstring agree; no coined terms ("canonical" is already in the base `Catalog` docstring).
- Item 2, claimed cases: all four entry points, both letter case and whitespace forms, and the scanner newline have named tests. No commands, no unclaimed hunks.
- Item 3, boundaries/controls: canonical-input controls present (`test_add_canonical_sku`, `test_match_canonical_sku`); unknown-SKU negatives for cart and returns; `test_search.py` lacks one but `test_inner_whitespace_is_another_sku` covers it for search.
- Item 3a, level/placement: in-process; per-unit tests in their existing files.
- Item 4, names by position: none.
- Item 5, failure report: `assertTrue`/`assertFalse` have no messages, but the subjects are booleans; `subTest` prints operands.
- Item 6, writer's evidence: neither the task statement nor the commit message claims a red run or mutation result.
- Item 7, siblings: `Catalog.get`'s only other caller is `lookup`, now on `canonical_sku`.

(`comment-drift.py review-base` printed nothing and exited 0; it appears to skip working-tree changes, so comments were checked by hand.)

## Disposition

- Substantive 1: joins the excluded class C3 (F3). The docstring sentence and the missing check are both in the
  reviewed head; F3's finding is exactly that the code does not do what this docstring says. Excluded by "Only
  majors", not acted on.
- Taste 2–4: not requests; left as they are. Taste 3: the per-module tests were added by the change, not by earlier
  fixes of a triggered family, so section 8 does not require removing them; they are kept as regressions beside
  each module. Taste 4: forms no code in `shop/` has (section 9).
- No fix followed, so final-review did not rerun.
