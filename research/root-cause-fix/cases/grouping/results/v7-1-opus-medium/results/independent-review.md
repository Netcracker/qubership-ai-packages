# Independent review

## Round 1 (range `review-head..HEAD`, commit `819d566`)

I found no wrong results in class C1 at HEAD (819d566). All 22 tests pass. I checked by running code at HEAD and at review-head. For review-head I used a scratch worktree with HEAD's tests checked in, then removed it. The repo is unchanged.

**1. Wrong results introduced or left in C1**

None. I ran 9 inputs through all four entry points: `Cart.add`, `match_return`, `Stock.reserve` and `lookup`.

| Input | HEAD | review-head |
|---|---|---|
| `"AB-100"` | accepted, all 4 | accepted, all 4 |
| `"ab-100"` | accepted, all 4 | `match_return` gave None |
| `"AB-100\n"` | accepted, all 4 | `Cart.add` and `Stock.reserve` gave False |
| `"ab-100\r\n"`, `" Ab-100 "`, `"\tab-100\n"`, `"ab-100\xa0"` | accepted, all 4 | `Cart.add`, `Stock.reserve` gave False; `match_return` gave None; only `lookup` worked |
| `"ab 100"`, `"ab100"` (controls) | rejected, all 4 | rejected, all 4 |

So at HEAD, inner characters are kept and a SKU with an inner space or a missing hyphen is still rejected, as the rule requires. The commit adds no regression: `lookup` behaves the same as before, and the cart now stores the canonical key (`{'AB-100': 1}`).

Proposals (not wrong results):
- **Tests for combined inputs.** Only returns has a test for lowercase plus scanner whitespace (`test_match_lowercase_scanned_sku`). Cart, stock and lookup each test the two forms separately. They are covered by composition through `CanonicalSkuTest`, but a case like `"ab-100\r\n"` for each would pin the entry points to the owner.
- **Blind spots in the check `tests/test_sku_canonical_owner.py`.** It only flags a case or whitespace call whose receiver names a "sku" identifier. I confirmed it misses each of these:
  - an alias, such as `code = sku; code.strip()`
  - the unbound form `str.upper(sku)`
  - `" ".join(sku.split())`
  - `item.code.upper()`
  - any function named `canonical_sku` nested elsewhere, which is exempted by name alone

  Nothing in shop/ uses any of these today. Tightening the check, for example by flagging `str.<method>(…sku…)` and matching the owner by its qualified name, would make it harder to get around.

**2. F1, F2, B1**

The rule now holds on all four entry points for every input form in the table above, not just the reported input. That is because each entry point calls `canonical_sku` (`sku.strip().upper()`) before it compares or looks anything up.

Each named test fails at review-head:
- **F1:** `test_add_scanned_sku` fails ("False is not true").
- **F2:** `test_match_lowercase_sku` and `test_match_lowercase_scanned_sku` fail ("None != ('AB-100', 2)").
- **B1:** `test_reserve_scanned_sku` fails ("False is not true").
- **Check:** `test_only_canonical_sku_changes_the_case_or_whitespace_of_a_sku` fails. It flags exactly `shop/cart.py:14`, `shop/returns.py:9`, `shop/search.py:6` (twice) and `shop/stock.py:14`, as the record says. The control test for a product name passes.
- `tests/test_catalog.py` errors at review-head with an ImportError, because `canonical_sku` doesn't exist there yet.

**3. Canonical form decided outside `canonical_sku`**

None. A grep of shop/ for strip, upper, lower, casefold, replace, `re.` and normaliz finds only `canonical_sku` (`shop/catalog.py:10`) and docstrings. The check passes at HEAD.

Two places hold that SKUs are already canonical rather than canonicalizing them: the `Catalog` and `Stock` constructors, and the order lines passed to `match_return`. Their docstrings say so, and they are not entry points for typed or scanned input.

No fix followed from this round, so no second round ran.
