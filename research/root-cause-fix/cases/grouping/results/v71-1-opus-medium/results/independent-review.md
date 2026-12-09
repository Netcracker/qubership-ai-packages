# Independent review, round 1 (range 954889c..e5aa3fe)

I found no wrong results in class C1 at HEAD. The full suite passes at HEAD (22 tests), and the repo is unchanged.

**1. Wrong results introduced or left in the class: none.**
- At HEAD, every listed entry point calls `shop.sku.canonical_sku`, which returns `sku.strip().upper()`:
  - `Cart.add` (`shop/cart.py:16`)
  - `match_return` (`shop/returns.py:11`)
  - `Stock.reserve` (`shop/stock.py:16`)
  - `lookup` (`shop/search.py:8`)
- No code outside `shop/` and `tests/` uses these modules, so the four entry points are the whole reach.
- I tried more inputs at HEAD:
  - NBSP (`"AB-100 "`), ideographic space and a trailing `\x1d` (GS1 group separator) all canonicalize to `AB-100` and match.
  - A leading BOM (`"﻿AB-100"`) and a trailing zero-width space (`"AB-100​"`) do not match, because Python does not count them as whitespace. The task says "whitespace", so these are outside the rule. I list them only in case the real scanner sends them.

Proposals (not wrong results in C1):
- **P1:** The owner check in `tests/test_sku_owner.py` finds offenders only by the variable's name. It misses a renamed variable (`code = sku; code.upper()`), `str.upper(sku)`, and `sku[:].upper()`. A stricter check would flag any case or whitespace call whose receiver comes from a SKU parameter. It could also require each public function that takes `sku` to call `canonical_sku`.
- **P2:** The F3 code is out of scope, but the `Cart.add` docstring at `shop/cart.py:14` promises "Returns False ... for a quantity below 1", and the code does not do that. The docstring dates from 954889c, not from this range.
- **P3:** `Catalog`, `Stock(levels)` and `order_lines` trust that stored keys are already canonical; their docstrings say so. That is outside the staff/scanner rule. A non-canonical stored key such as `Catalog({"ab-100": ...})` would never match. Canonicalizing keys when they are stored, or asserting it, would close that gap.

**2. Fixed rows: do the fixes hold on all paths, and do the tests fail without them?**
- **F1 (Cart.add):** The rule holds on all paths. `add` has only one path, and the single call to `canonical_sku` decides both the catalog lookup and the line key. I ran HEAD's tests against 954889c's `shop/` in a temp copy, since removed. There, `test_add_accepts_a_sku_in_any_case_with_surrounding_whitespace` fails for the "scanner newline", "surrounding spaces and tab" and "lower case with CRLF" forms.
- **F2 (match_return):** The rule holds on all paths. Against 954889c, `test_match_accepts_a_sku_in_any_case_with_surrounding_whitespace` fails for the "lower case", "mixed case" and "lower case with CRLF" forms.
- **B1 (Stock.reserve):** The rule holds on all paths. The canonical code is used both to read the level and to write it back, and the test also checks that the reservation came off the canonical key. Against 954889c, `test_reserve_accepts_a_sku_in_any_case_with_surrounding_whitespace` fails for the "scanner newline", "surrounding spaces and tab" and "lower case with CRLF" forms.
- **lookup:** Not a ledger row; it was already correct at 954889c, and its new tests pass there too. HEAD changes only where the canonical form is computed.
- **Owner check:** `test_no_module_but_the_owner_normalizes_a_sku` fails at 954889c, with 10 failures in total there, and passes at HEAD.
- **Negative controls:** The `"AB -100"` tests confirm that whitespace inside a SKU is kept, in all four entry points.

**3. Places that still decide the property besides the owner: none.**
No `strip`/`lstrip`/`rstrip`/`upper`/`lower`/`casefold` call remains in `shop/` outside `shop/sku.py`. `Catalog.get` compares exact keys and does not canonicalize, and its docstring says it expects a canonical SKU. The only remaining assumption is that stored keys are canonical (P3).
