# Independent review

One round, over `3bfd257..f4775c6`, by a reviewer in a fresh context.

## Round 1: findings as the reviewer gave them

**1. Wrong results**

None found.

All four entry points (`Cart.add`, `match_return`, `Stock.reserve`, `lookup`) now give the same answer for every input I tried:

| Input | HEAD | 3bfd257 |
| --- | --- | --- |
| `AB-100\n`, `AB-100\r\n`, `' \tAB-100\x0b'`, `'\xa0AB-100 '`, `AB-100\x1d` | all four find AB-100 | cart and stock: False; returns and lookup: found |
| `ab-100\r\n`, `ab-100 \n` | all four find AB-100 | cart and stock: False; returns: None; lookup: found |
| `AB-100\x00`, `﻿AB-100`, `AB‑100` (non-breaking hyphen), `ＡＢ-100` (full-width) | all four reject | all four reject |

The four rejected inputs differ from AB-100 by characters that are not whitespace or case, so rejecting them is what the rule asks for. `lookup` behaves exactly as before, because its expression was already `strip().upper()`. Nothing else in the repo calls these entry points, so there are no other callers to check.

**Proposals (not wrong results under K1)**

- **Docstring newline, `shop/catalog.py:7`:** the `canonical_sku` docstring is not a raw string, so the `\n` in `" ab-100\n"` is a real newline. The help text reads ``` ``" ab-100 ``` and breaks off there. Make it `r"""` or write `\\n`.
- **Non-ASCII letters that upper-case to ASCII:** `str.upper()` turns some of them into ASCII, so a SKU that was never typed can match a catalog item. `"ıd-100".upper()` gives `"ID-100"`, `"ﬀ-1"` gives `"FF-1"`, and `"straße"` gives `"STRASSE"`. This is not new: it happened at 3bfd257 too. If SKUs are ASCII, reject non-ASCII input or upper-case only ASCII letters.
- **Narrow owner check, `tests/test_sku_owner.py`:** it only flags calls whose receiver is a bare name containing `sku`. I fed it these snippets and it flagged none of them: `self.sku.upper()`, `str.upper(sku)`, `code = sku; code.strip()`, `sku.replace("\n", "")`, a parameter named `code`, and a nested function inside `canonical_sku`. It fits shop/ as it is today, but it is weaker than "fails on any other place".
- **Duplicate tests:** `tests/test_cart.py`, `test_returns.py`, `test_stock.py` and `test_search.py` still hold case and whitespace tests that `test_sku_input.py` now covers. They could be removed.
- **Stored keys are not canonicalized:** `Catalog.__init__` and `Stock.__init__` keep keys exactly as given and rely on the docstring promise that they are canonical. Building them from a list that is not canonical would make every lookup miss. That falls outside K1's input rule.

**2. F1, F2, B1: the rule on all paths, and whether the tests fail without the fix**

The fix removes the cause rather than handling the reported inputs. All four entry points call the single `canonical_sku`, so the rule holds for every case and whitespace variant, not just `"AB-100\n"` and `"ab-100"`. It also covers the extra Unicode whitespace that `str.strip` removes (`\x0b`, `\xa0`, ` `, `\x1d`).

I copied the two new test files into a scratch worktree at 3bfd257 and ran them. They fail without the fix:

- **F1, `test_cart_adds_the_catalog_item`:** 5 subtests fail, every input with whitespace.
- **F2, `test_return_matches_the_order_line`:** 5 subtests fail, every input not already upper case.
- **B1, `test_stock_reserves_the_item`:** 5 subtests fail, every input with whitespace.
- **`test_sku_owner`:** flags `shop/cart.py:14`, `shop/returns.py:9`, `shop/search.py:6` and `shop/stock.py:14`, as the record says.

That is 19 failures in total. The lookup test and the tests that reject other SKUs pass at 3bfd257, as they should.

**3. Other places in shop/ that decide a SKU's canonical form**

None. Searching shop/ for `strip`, `upper`, `lower`, `casefold` and `replace` finds only `canonical_sku` itself (`shop/catalog.py:10`) and docstrings.

## What became of them

The docstring newline was a defect this run introduced: ledger R1-1, fixed in `603e6c7` (wording-only, no new round).
The other four proposals are ledger rows R1-2 to R1-5, declined. No later commit changed the code users run, so no
second round was owed.
