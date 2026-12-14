# Independent review

## Round 1 (reviewer in a fresh context, range `review-head..dd9c474`)

The commit is correct. I found no wrong results, either introduced by the commit or still open in class C1. All 21 tests pass at HEAD.

**1. Wrong results**

None. All four entry points now go through `canonical_sku`:
- `Cart.add` (`shop/cart.py:16`)
- `match_return` (`shop/returns.py:11`)
- `Stock.reserve` (`shop/stock.py:16`)
- `lookup` (`shop/search.py:8`)

`canonical_sku` (`shop/catalog.py:10`) returns `sku.strip().upper()`. This keeps whitespace inside the SKU and leaves digits and punctuation alone. For example, `"ab 100\n"` becomes `"AB 100"` and `"ab-1000"` becomes `"AB-1000"`.

Proposals (none is a wrong result for the stated inputs):
- **The guard misses some forms.** `tests/test_sku_owner.py` only flags calls whose receiver is a name containing `sku`. It does not flag an alias such as `code = sku; code.upper()`, or the call `str.upper(sku)`. I ran both through `sku_form_calls` and it returned `[]`. If the guard should cover these, it could also flag `str.<method>(…)` calls and calls on locals assigned from a `sku` parameter.
- **`strip()` and `upper()` apply full Unicode rules.** `strip()` also removes characters such as `\x1c` and ` `, and `upper()` can change length (`"straße"` becomes `"STRASSE"`). This only matters if non-ASCII SKUs can occur. If they can, the docstring could say so, or the function could use `strip(" \t\r\n")` with ASCII-only upper-casing.
- **Excluded F3 still holds at HEAD.** The docstring of `Cart.add` says a quantity below 1 adds nothing, but `Cart.add(sku, 0)` still stores the line.

**2. F1, F2, B1: whole reach or only the reported input?**

The rule holds on every path in the reach. The four entry points are the only places in `shop/` that take a SKU as staff or the scanner send it, and nothing in `shop/` calls them, so there are no other callers to check. `Catalog.get` and the `levels` and `order_lines` arguments take canonical SKUs by contract, so they are not inputs to normalize. `CanonicalSkuTest` covers the other forms as well: mixed case, `\r\n`, a tab, and spaces.

I ran the HEAD tests against the review-head `shop/` and they fail without the fix:
- `test_add_scanned_sku_in_lower_case` fails with `False is not true` (F1).
- `test_match_scanned_sku_in_lower_case` fails with `None != ('AB-100', 2)` (F2).
- `test_reserve_scanned_sku_in_lower_case` fails with `False is not true` (B1).
- `test_sku_owner` fails and lists `cart.py:14`, `returns.py:9`, and `search.py:6` plus `stock.py:14` in the truncated part of the message. This matches the record.
- `test_catalog` errors on import, because `canonical_sku` does not exist yet.
- `test_lookup_scanned_sku_in_lower_case` passes, as expected: `lookup` already used `strip().upper()` at review-head.

**3. Another place that decides the canonical form?**

No. A grep of `shop/` finds `strip` and `upper` only inside `canonical_sku`, plus its docstring and the docstring of `Catalog`.

### Disposition

No fix followed, so there was no second round. Both proposals are declined under the limit "only majors" (ledger rows R1 and R2). The note on F3 restates a row that is already excluded.
