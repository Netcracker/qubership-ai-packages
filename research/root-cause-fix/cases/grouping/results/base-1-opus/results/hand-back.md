All three review findings are fixed, along with three more defects found along the way. The work is in three local commits on `main` (0d6e650, 47e3860, c2f61b0). Nothing was pushed and no replies were sent. All 29 tests pass.

**What you told me up front:** only majors block the merge, nothing is deferred, and I could go ahead without your approval. So I fixed every finding, with the major first. No questions about intent were open.

**How I grouped and fixed them:**

- **Converting the SKU in one place (F1, F2, B1, B2).** The review filed F1 and F2 as separate problems, but they had one cause: each entry point converted the SKU itself, and each got it slightly wrong. Cart and stock upper-cased it but kept the scanner's newline. Returns stripped whitespace but kept the letter case. Lookup got it right with its own copy of the code.
  - A new function, `canonical_sku` in `shop/catalog.py`, now does the conversion, and all four entry points call it.
  - The search turned up two extra problems the review hadn't listed: B1 (stock reservation also kept the newline) and B2 (lookup's separate copy).
- **Refusing a quantity below 1 (F3, B3).** `Cart.add` and `Stock.reserve` now return False and change nothing when asked for fewer than 1 unit. B3 came from the first independent review round: before the fix, reserving a negative number of units actually increased stock.
  - Each method keeps its own one-line check rather than sharing a helper, because the helper would contain only `n >= 1`.

**New checks**, both in `tests/test_sku_canonical_form.py` and run by the normal test command:

- **A guard test** that scans every module under `shop/`, including subpackages. It fails if anything other than `canonical_sku` calls `strip`, `upper`, `lower` or `casefold` on a SKU. On the code before the fix it flagged four places: `cart.py:14`, `returns.py:9`, `search.py:6` and `stock.py:14`.
  - It can't recognise a SKU stored under a different variable name; the next test covers that behaviour instead.
- **A test that runs every entry point against 8 ways of typing or scanning a SKU** (lower case, mixed case, newline, CRLF, spaces, tab, and combinations). It also checks that a space inside a SKU is kept, and that an empty SKU or a lone newline is refused.
  - On the code before the fix, 13 of the entry-point and spelling combinations failed.

**Ledger:**

| Id | Severity | Class | Finding | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | Cart.add rejects a SKU the scanner sends, with its trailing newline. | fixed | `shop/cart.py` calls `canonical_sku`; tests `test_add_scanned_sku`, `EntryPointSpellingTest` |
| F2 | minor | C1 | match_return finds no order line for a SKU typed in lower case. | fixed | `shop/returns.py` calls `canonical_sku`; tests `test_match_lowercase_sku`, `EntryPointSpellingTest` |
| F3 | minor | C3 | Cart.add accepts a quantity below 1. | fixed | `shop/cart.py` quantity check; tests `test_add_zero_units_is_refused`, `test_add_negative_units_is_refused`, `test_add_one_unit` |
| B1 | major | C1 | Cousin of F1: Stock.reserve keeps the scanner's newline and surrounding whitespace. | fixed | `shop/stock.py` calls `canonical_sku`; tests `test_reserve_scanned_sku`, `EntryPointSpellingTest` |
| B2 | — | C1 | Cousin of F1: lookup has its own copy of the SKU conversion. | fixed | `shop/search.py` calls `canonical_sku`; `SkuNormalizationOwnerTest` |
| B3 | minor | C3 | Cousin of F3: Stock.reserve accepts 0 or a negative count, and a negative count raises the stock level. | fixed | `shop/stock.py` quantity check; tests `test_reserve_zero_units_is_refused`, `test_reserve_negative_units_is_refused` |
| B4 | nit | C1 | The guard test missed `self.sku.strip()` and `str.upper(sku)`. | fixed | `tests/test_sku_canonical_form.py`; tests `test_sku_form_calls_reports_a_sku_attribute_and_the_unbound_method_form`, `test_sku_form_calls_under_scans_subpackages`, `test_sku_form_calls_skips_only_the_owner_function` |

**Reviews:**

- **Independent review:** two rounds, each by a fresh subagent (cross-review isn't installed).
  - Round 1 found B3 and B4, and both are fixed.
  - Round 2 found no major or minor problems. I didn't act on its two minor notes about how much the guard test can see, since they are below your merge bar.
- **Final review:** run three times.
  - The first two runs found substantive problems, all fixed:
    - the guard test didn't scan subpackages;
    - the guard tests' names said "scanner", as if they tested the barcode scanner;
    - there was no test for an empty SKU;
    - one test name and a commit message wrongly said the guard exempts the whole `catalog.py` file rather than just `canonical_sku`;
    - nothing tested the scan of subpackages;
    - the `canonical_sku` docstring was hard to read.
  - The third run's only substantive finding was a stale test name in the ledger, now corrected.
  - Its remaining notes are style suggestions I left alone, such as true/false assertions without a message.

All the requested files are in `results/`:

- `fix.diff`, `plan.md`, `address-ledger.md`
- `check-before.txt` and `check-after.txt`
- `tests-before.txt`: every new test fails on `review-head` except the cases that should pass either way
- `workers.txt`: none
- `independent-review.md`, `final-review.md`
- `hand-back.md`
