# Plan for fixture/grouping#1

Start `c92b3172967a19d4155e699a82270be55298a114` (`review-head`). The 12 tests in `python3 -m unittest discover -s tests -t .` passed at the start.

## C1. Canonical SKUs for staff and scanner input

**Rule.** Cart, returns, stock reservation, and item lookup match staff and scanner input by its uppercase SKU with surrounding whitespace removed.

**Findings.** F1, F2, B1. The source review grouped cart and returns separately. They share one cause because each input boundary computes its own version of the canonical key. F3 concerns quantity validation and belongs to C3.

**Change.** `shop.sku.normalize_sku` strips surrounding whitespace and converts the result to uppercase. Replace the inline decisions in `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` with calls to it. Shape `removes_cause`. Adding `strip()` in cart and stock, and `upper()` in returns, would also correct the known results while retaining four independent decisions. `lookup` is already correct and was added by the change under review, so the shared-owner fix includes it.

**Layer.** The staff and scanner input boundary owns the conversion through `normalize_sku`. The four entry points take plain strings, while catalog keys, order lines, stock levels, and cart lines use canonical strings. A new required input type would change those contracts. `Catalog.get` takes a canonical key and cannot own conversion for returns or stock, which do not go through it.

**Cousins.** Searched `shop/`, `tests/`, and `README.md` for SKU references, casing, and whitespace operations. In the reviewed change, cart and stock use `upper()`, returns uses `strip()`, and lookup applies both operations. `Catalog.get` and the catalog tests predate the change and operate on canonical keys. No untouched callers of the reviewed entry points appeared in the search. The reviewed commit introduced all four operations. No earlier repair for this class appeared in the history or the request directory.

**Axes.** Four entry points, with uppercase, lowercase, and mixed-case spelling crossed with unpadded input, leading whitespace, trailing whitespace, a scanner newline, and whitespace on both ends. Unmatched input covers an unknown key, empty input, whitespace alone, and interior whitespace.

**Tests.** Exercise the shared `SKU_SPELLINGS` table beside the existing tests of `Cart.add`, `match_return`, `Stock.reserve`, and `lookup`. Assert the canonical cart line, matching order line, depletion of canonical stock, or catalog item, respectively. Exercise unmatched inputs through all four entry points. Run all added or changed methods with production code from `review-head` and the full discovery suite after the fix.

**Boundary.** `"AB -100"` stays unmatched when the known key is `"AB-100"`. Stripping interior spaces would match a different SKU. Canonical and unknown inputs preserve their results.

**Check.** `tests/test_sku_architecture.py` uses the Python AST to report direct case and whitespace conversion calls on a name spelled `sku` under `shop/`, except inside `shop.sku.normalize_sku`. Ordinary text undergoing the same operations is a control. The check covers C1 and runs through `python3 -m unittest discover -s tests -t .`. It checks ownership for the forms in this change. Behavioral tests check the conversion itself.

**Results.** Commit `5a82f03` fixes F1, F2, and B1. In `results/tests-before.txt`, 12 padded cart cases, 10 lowercase or mixed-case return cases, and 12 padded stock cases fail on `review-head`. Lookup and unmatched inputs pass. The check reports four sites before the fix in `results/check-before.txt`. Cart, returns, and stock rejected valid input. Lookup's already-correct conversion moved to the owner with the rest. The check's ordinary-text control passes before and after. Both check tests pass on the final head in `results/check-after.txt`. The full suite passed on `5a82f03` (14 tests).

## C3. Minimum cart quantity

**Rule.** `Cart.add` returns `False` and leaves cart lines intact when the quantity is below one, including for typed and scanned SKUs.

**Findings.** F3 and B2. F3 initially fell outside the majors-only limit. B2 entered the class when C1 made a previously rejected scanner input reach the cart update. The address-review regression rule brings the entire quantity class into scope.

**Change.** Check `quantity < 1` in `Cart.add` before updating `_lines`. Shape `removes_cause`.

**Layer.** `Cart.add` owns the minimum because it is the only cart operation that adds units. `Stock.reserve` implements a separate availability contract.

**Cousins.** Searched `shop/` and `tests/` for `Cart`, `quantity`, and `_lines`. Cart line quantities change only in `Cart.add`. No caller implements the minimum separately. The original cart implementation introduced the docstring and the write without a minimum check. The first review commit exposed the missed check for scanner input.

**Axes.** Known canonical SKU and scanner SKU, crossed with a negative quantity, zero, and a fraction below one. Exercise rejection with an empty cart and with an existing line. Other unmatched inputs are covered by C1.

**Tests.** `CartTest.test_add_quantity_below_one_leaves_cart_empty` and `CartTest.test_add_quantity_below_one_preserves_existing_line` cover the invalid combinations. Run them on `review-head`, on `5a82f03` before the guard, and with the guard. The existing cart tests cover valid quantities one and two.

**Boundary.** A known SKU with quantity one adds a unit. The C1 spelling table exercises the boundary with canonical and scanned SKUs.

**Results.** Commit `4f76f61` fixes F3 and B2. With the final tests on `review-head`, six canonical-SKU quantity subtests fail and six scanner-SKU quantity subtests pass. On `5a82f03`, all 12 quantity subtests fail, including scanned input with zero or negative quantity, in `quantity-before.txt` in the address-review directory. Both quantity tests pass with the guard in `quantity-after.txt`. The full suite passes at final head `b0cc2e1` in `results/tests-after.txt` (16 tests).

## C4. Unicode case equivalence for distinct SKU keys

**Finding.** B3 is a minor outside the majors-only limit. The lowercase `ß` uppercases to `SS`, so applying the shared conversion cannot match it to a stored `ẞ`. The result predates both commits. Choosing a case-equivalence rule would also need to account for catalog keys such as `SS-100` and `ẞ-100`, which Python case-folds to the same string. This decision is separate from applying the existing canonical conversion consistently.

## C5. Scope of the architecture test name

**Rule.** The architecture test's name and diagnostics describe the direct method calls on `sku` that it inspects.

**Finding.** B4. The wording came from this run and is part of delivering the C1 check.

**Places.** Commit `b0cc2e1` renames the tests and matching helper in `tests/test_sku_architecture.py` and narrows the assertion message. The C1 record already specifies the receiver pattern. The pattern and assertions keep the same coverage, with the same four sites reported on `review-head` and both check tests passing on `b0cc2e1`.
