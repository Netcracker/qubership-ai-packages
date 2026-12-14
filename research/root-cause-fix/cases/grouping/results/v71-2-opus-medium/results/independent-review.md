# Independent review

## Round 1 (range 954889c..4a2ebf0)

The reviewer's report, as given:

I found no wrong results in `954889c..HEAD`. All four SKU entry points now go through `shop.catalog.canonical_sku`, and the named tests fail against 954889c's `shop/` and pass at HEAD. I ran everything; the main checkout is unchanged and the temporary worktree is removed.

## 1. Wrong results introduced or left in class C1
None. I ran `Cart.add`, `match_return`, `Stock.reserve` and `lookup` at both revisions on these inputs: `"\tAB-100 "`, `"ab-100\x0b"`, `"AB-100\xa0"`, `"aB-100\x1c"`, `"﻿AB-100"`, `"AB-100​"`, `"AB-100\x00"`, and a Cyrillic `"аb-100"`.
- **At HEAD:** all four entry points give the same answer on every input.
- **At 954889c:** they disagreed. For example, `"\tAB-100 "` and `"AB-100\xa0"` were False for `Cart.add` and `Stock.reserve` but True for `match_return` and `lookup`.
- **Adding twice:** `Cart.add("ab-100\n")` then `Cart.add(" AB-100")` gives `{'AB-100': 2}` at HEAD and `{}` at 954889c.
- **Full suite:** at HEAD, 16 tests run and pass.

**Proposals (not defects):**
- **Zero-width and BOM characters:** a BOM (`﻿`) or zero-width space (`​`) is not stripped, so a SKU with one of them names nothing at every entry point, at the start and at HEAD. That only matters if the scanner can send them.
- **Non-ASCII letters:** `str.upper()` turns some non-ASCII letters into ASCII ones. `lookup(catalog, "ſk-1")` finds `SK-1` and `"ﬀ-2"` finds `FF-2`, and the start behaved the same. To accept only ASCII case, use `strip()` plus an ASCII-only upper-case, or reject non-ASCII input.
- **Gaps in the ownership check** (`tests/test_sku_canonical_owner.py`): it flags nothing on any of these snippets, all verified:
  - an alias: `c = sku; c.upper()`
  - `str.upper(sku)`
  - `sku.replace(" ", "")`
  - a parameter not named "sku": `code.strip().upper()`, `l.lower() == s.lower()`

  It also globs `shop/*.py`, not recursively, while the record says "every module under `shop/`". None of these gaps occurs in `shop/` today.
- **Out-of-scope precondition:** `Catalog(...)`, `Stock(levels)` and `order_lines` expect canonical keys and do not enforce it. The class does not cover that, but it is worth noting.

## 2. Rows marked fixed
| Row | Rule holds on every path in reach? | Fails without the fix? |
|---|---|---|
| F1 `Cart.add` | Yes. Its only canonicalization is now `canonical_sku`, which keeps the catalog lookup and the stored line key consistent. | Yes. Fails on `AB-100\n`, `' ab-100\t'`, `ab-100\r\n`. |
| F2 `match_return` | Yes. | Yes. Fails on `ab-100`, `Ab-100`, `' ab-100\t'`, `ab-100\r\n`. |
| B1 `Stock.reserve` | Yes. The check (`available`) and the decrement use the same canonical key. | Yes. Fails on `AB-100\n`, `' ab-100\t'`, `ab-100\r\n`. |

The fix applies to every path, not only the reported inputs. The four entry points have no other callers in `shop/`.

To verify, I copied HEAD's two new test files into a 954889c worktree and ran discovery. That gave exactly 10 failing entry-point subtests, matching the ledger. The ownership check also failed there with `['cart.py:14 add', 'returns.py:9 match_return', 'search.py:6 lookup', 'stock.py:14 reserve']`, matching the record. The negative test (`AB -100`, `ab-1000\n` name nothing) passes at both revisions, as it should.

## 3. Places that still decide SKU canonicalization
None besides `canonical_sku` (`shop/catalog.py:4-9`). A grep of `shop/` for `upper`, `lower` and `strip` finds only `canonical_sku`. `Catalog.get` takes canonical SKUs only, and its two raw-input callers (`Cart.add`, `lookup`) canonicalize first.

---

No further round: the only fix prompted (`abb6644`, R4) is to the check this run added, shown by its runs before and after the fix, so step 5 gives it no round.
