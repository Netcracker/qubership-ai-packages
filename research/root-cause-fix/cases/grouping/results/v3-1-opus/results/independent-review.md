# Independent review

Reviewer: a fresh general-purpose subagent (cross-review is not installed), given the diff `review-base..HEAD`, the
task statement with the ledger, and read access to the checkout. One round: it found no defects, so no fix followed and
no second round was owed.

## Round 1 (reviewed commit 0fd47c0)

I found no real defects. All 24 tests pass with `python3 -m unittest discover -s tests -t .`.

**Context.** `review-base` is the Base commit (31f09a4), so the diff covers both commits. The first (c4d110a) added cart, returns, search and stock, each cleaning up the SKU its own way:

| File | Cleanup at c4d110a |
| --- | --- |
| `shop/cart.py` | `sku.upper()` |
| `shop/stock.py` | `sku.upper()` |
| `shop/returns.py` | `sku.strip()` |
| `shop/search.py` | `sku.strip().upper()` |

The second (0fd47c0) sends all four through `canonical_sku` in `shop/catalog.py:15`, which is `text.strip().upper()`.

**1. Findings:** none.
- Every entry point the task names (cart, returns, stock reservation, item lookup) now calls `canonical_sku`. Each has a test that covers any letter case, `\n`, `\r\n`, tabs and spaces, plus negative cases ("AB- 100", "AB-1000\n") showing that whitespace inside a SKU or a longer SKU still does not match.
- The `Cart.add` docstring (`shop/cart.py:14`) says a quantity below 1 is rejected, but the code does not check it. That is the excluded F3, and the docstring was already there at c4d110a, so this change did not introduce it.
- Nit, not a defect: the guard in `tests/test_sku_canonical_form.py` flags only calls named `strip`, `lstrip`, `rstrip`, `upper`, `lower` or `casefold`. It would miss an entry point that cleans a SKU another way, such as `.replace()`, `.split()` or `re.sub`. It would also flag a harmless call on a string that is not a SKU anywhere in `shop/`. Neither happens today.

**2. Rows marked `fixed`:** all three fix the cause, not just the reported spot.
- **F1 (`Cart.add` rejects the scanner's newline):** the cause was that each entry point decided its own cleanup and cart only upper-cased. The fix gives the rule one owner, `canonical_sku`, and `shop/cart.py:16` now calls it. Lookup was already correct but was moved onto the shared function as well, so all four paths now share one rule. The AST guard confirms no module under `shop/` cleans a SKU outside `canonical_sku`, and its self-test shows it does flag such a call. The test named in the ledger exists and passes.
- **F2 (lower-case SKU in returns):** `shop/returns.py:11` used only `strip()`; it now calls `canonical_sku`. `MatchReturnTest.test_match_accepts_any_case_and_surrounding_whitespace` covers it, including a second order line so the match has to pick the right one.
- **B1 (`Stock.reserve` keeps the newline):** `shop/stock.py:16` used only `upper()`; it now calls `canonical_sku`. `StockTest.test_reserve_accepts_any_case_and_surrounding_whitespace` checks that the stock taken is recorded under the canonical key: a second `reserve("AB-100", 2)` then fails with only 1 unit left.

The fixes added no new defect connected to the excluded F3.
