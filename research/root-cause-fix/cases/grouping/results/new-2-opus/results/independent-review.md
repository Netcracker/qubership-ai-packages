# Independent review

The reviewer was a fresh general-purpose subagent in each round (`cross-review` is not installed). Each one got the
diff `review-base..HEAD`, the task statement, and the ledger, but not the plan. Five rounds ran, the most allowed.
Below are each round's findings as the reviewer gave them, then the reviewer's verdict on the ledger rows marked
`fixed`. What this session did with each finding is in the ledger rows R1-1 to R5-1.

## Round 1 (head 8d1399f)

**1. Findings**

- **minor — `tests/test_sku_owner.py:27-30`: the guard test misses code that copies or wraps the SKU first.** It only
  reports a call whose base object is a plain variable with "sku" in its name. Each of these passes the guard:
  - `code = sku` followed by `code.upper()`
  - `str.strip(sku)`
  - `self.sku.strip()`, where the base is an attribute, not a plain variable

  Because the guard only looks for normalizing calls, it also cannot see a new entry point that never normalizes the
  SKU at all. Only `tests/test_sku_input.py` covers that, and only for the four entry points it lists. So the guard does
  not find the A1 class whole; the ledger cites it as the F1 guard.
- **nit — tests duplicated by the matrix in `tests/test_sku_input.py`.** These earlier per-file cases repeat rows of the
  new matrix and could be removed:
  - `tests/test_cart.py` `test_add_lowercase_sku`
  - `tests/test_returns.py` `test_match_scanned_sku`
  - `tests/test_search.py` `test_lookup_lowercase_sku` and `test_lookup_scanned_sku`
  - `tests/test_stock.py` `test_reserve_lowercase_sku`
- **F3, for reference only:** the `Cart.add` docstring in `shop/cart.py` still says it returns False for a quantity
  below 1, which the code does not check. That docstring was already there in `fbf31db`, so the fix did not make F3
  worse.

**2. Ledger rows marked `fixed`:** F1, F2, B1 fixed at the cause: one rule ("strip, then upper-case") now lives in
`canonical_sku` (`shop/catalog.py:4`), and `shop/search.py` uses it too.

## Round 2 (head 6ea70b1)

**1. Findings**

**`shop/cart.py:14` (minor): the docstring promises a check the code does not make.**
- The docstring says `Cart.add` "Returns False, and adds nothing, for an unknown SKU or a quantity below 1". The code
  never checks the quantity.
- Failing input: `Cart(Catalog({"AB-100": ...}))` with `add("AB-100", 0)` returns True. Then `add("AB-100", -3)`
  returns True and `lines()` is `{'AB-100': -3}`.
- F3 was excluded as "Only majors", which is fair for the behaviour. But the docstring now states that behaviour as the
  contract. Either drop the "quantity below 1" clause or fix F3.

**`tests/test_sku_owner.py:28-32` (minor): the guard misses the `str(sku)` constructor form.**
- `str(sku).strip()` returns `[]`. The receiver is a `Call` whose `func` is a `Name`, not an `Attribute`, so the
  `while` loop stops and the name resolves to `""`.
- `line["sku"].strip()` (a subscript) is missed for the same reason.
- R1-1 says the guard now reports "the `str` and attribute forms". It catches only `str.strip(sku)`. `str(sku).strip()`
  is the more common way to write it.
- The control test (`test_the_guard_reports_a_sku_but_not_another_value`) has no row for either form, so the guard and
  its docstring overclaim.

**`tests/test_sku_owner.py:44` (nit): the guard scans only the top level of `shop/`.**
- `SHOP.glob("*.py")` skips subpackages, so a `shop/pos/scan.py` that calls `sku.strip()` would pass unnoticed.
  `rglob` would cover them.

**2. Ledger rows marked `fixed`:** F1, F2, B1 fixed at the cause. R1-1 partly fixed: `str.strip(sku)` and
`self.sku.strip()` are reported; `str(sku).strip()` and subscripts are still missed.

## Round 3 (head b036060)

**1. Findings**

| # | File:line | Defect | Failing input or scenario | Severity |
|---|---|---|---|---|
| G1 | `tests/test_sku_owner.py:31` (`inside_owner = inside_owner or node.name == OWNER`) | The guard skips any function named `canonical_sku`, anywhere in `shop/`, including a method. The assertion message claims "outside shop.catalog.canonical_sku". | `class Cart:` with `def canonical_sku(self, sku): return sku.strip()` in `cart.py` is a second normalization, and the guard reports `[]` (I ran it). | minor |
| G2 | `tests/test_sku_owner.py:33-38` | Only a *call* to a normalizing method is found. Passing the `str` method as a value is not, even though R1-1 named the `str.strip(sku)` form. | `list(map(str.upper, skus))` gives `[]` (I ran it). `"".join(sku.split())` and `sku.title()` also give `[]` because `split` and `title` are not in `NORMALIZING_METHODS`. | minor |
| G3 | `tests/test_sku_owner.py:10-18` and the control test at 57-82 | Because the guard checks the whole expression, a value that only *uses* a SKU is reported as a SKU, and no control row pins this down either way. | `name.get(sku).upper()` and `canonical_sku(x).strip()` are both reported. | nit |
| G4 | `tests/test_sku_owner.py:83` | Only one blank line before `if __name__`. | n/a | nit |

**2. Ledger rows marked `fixed`:** F1, F2, B1, R2-2, R2-3 fixed. R1-1 partly fixed: the `str` method passed as a
value (G2) and a second `canonical_sku` owner (G1) are not.

## Round 4 (head 5653467)

**1. Findings**

- **minor**, `tests/test_sku_owner.py:61` (with `OWNER_MODULE` at line 7 and the check at line 33): the guard builds the
  file name with `str(path.relative_to(SHOP.parent))` and compares it with `"shop/catalog.py"`. On Windows that name is
  `shop\catalog.py`, so the real `canonical_sku` is never exempted. The guard then reports
  `shop\catalog.py:10: sku.strip().upper()`, and `test_only_canonical_sku_normalizes_a_sku` fails on code that is
  correct. The fix is to use `path.relative_to(SHOP.parent).as_posix()`. This came in with R3-1's owner check.

Nothing else.

**2. Ledger rows marked `fixed`:** F1, B1, F2, R1-1, R2-2, R2-3, R3-1, R3-4 fixed.

## Round 5 (head 2a80824)

**1. Findings**

**`tests/test_sku_owner.py:33-36`, minor: the tests do not pin the "module-level only" part of the R3-1 fix.** The
guard exempts only a `canonical_sku` at the top level of `shop/catalog.py`. A method named `canonical_sku` inside a
class in that same file should still be reported, and no test checks this. The test that reports `Cart.canonical_sku`
(`test_the_guard_reports_a_sku_but_not_another_value`) uses the file name `x.py`, where nothing is exempt anyway.
`test_the_guard_accepts_canonical_sku_in_shop_catalog` has no class in it.
- Mutation check: I changed `for node in tree.body` to `for node in ast.walk(tree)` in a scratch copy, which exempts
  every function named `canonical_sku` in `shop/catalog.py`, at any depth. The whole suite still passes.
- Failing scenario: someone adds `class Catalog: def canonical_sku(self, s): return s.strip()` to `shop/catalog.py`,
  and someone later "simplifies" the owner set to use `ast.walk`. The guard then stops reporting that method, and no
  test notices.
- Fix: in the `shop/catalog.py` test, add a class method named `canonical_sku` and expect it to be reported.

Nothing else.

**2. Ledger rows marked `fixed`:** F1, F2, B1, R1-1, R2-2, R2-3, R3-4, R4-1 fixed; R3-1 fixed for the reported place
but only half-pinned by tests (the finding above).
