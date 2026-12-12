# Plan: fixture/grouping#1 (local)

Limit given at invocation: "Only majors". No questions about intent were open.

The review's classes C1 (F1) and C2 (F2) have one cause and are merged into class A1 below (root-cause-fix §1):
`Cart.add` forgets to strip and `match_return` forgets to upper-case, because each entry point builds the canonical
SKU on its own. A1 holds the major F1, so the limit includes it whole, F2 with it. The review's C3 (F3) is a class of
one with only a minor member, so it is excluded.

## A1: a SKU as staff type it or the scanner sends it

**Rule.** Every entry point that takes a SKU from staff or the scanner compares it in canonical form, upper case with no
surrounding whitespace, whatever its letter case and surrounding whitespace.
**Findings.** F1, F2; cousin B1 (`Stock.reserve`).
**Change.** Add `canonical_sku(sku)` (`sku.strip().upper()`) to `shop/catalog.py`, next to the `Catalog` docstring
that defines the canonical form; `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` call it and lose their
own `strip`/`upper` calls. `removes_cause`.
**Layer.** One owner, `shop.catalog.canonical_sku`. A type (a `Sku` class) does not apply: the four entry points take a
plain `str` in their public signatures, and the package runs no type checker that would stop a caller from passing one.
`Catalog.get` is not the owner: its contract takes a canonical SKU, and `Cart`, `Stock`, and `match_return` compare
SKUs without going through it.
**Cousins.** Searched every function in `shop/` that takes a SKU: `Cart.add` (F1: no strip), `match_return` (F2: no
upper), `Stock.reserve` (B1, not reported: no strip, so `reserve("AB-100\n", 1)` returns False), `lookup` (right
today, moves to the owner), `Catalog.get` (takes a canonical SKU by contract, not an entry point), `Cart.lines`
(returns stored canonical keys).
**Axes.** Entry point (cart, returns, stock, lookup) by input form (canonical, lower case, trailing newline, trailing
CRLF, surrounding spaces and tab, lower case with trailing newline).
**Tests.** The forms are in `tests/sku_forms.py`; each entry point's test file (`test_cart.py`, `test_returns.py`,
`test_stock.py`, `test_search.py`) runs one subtest per form, named by the form, beside its other tests.
**Boundary.** Only surrounding whitespace and letter case go: `AB 100` and `AB-100` stay unknown where the shop holds
`AB100`, and an empty SKU and a lone newline stay unknown, at every entry point.
**Check.** A1 has three wrong members, so a check is considered. By construction: a guard test
`tests/test_sku_owner.py` parses every module under `shop/` (subpackages included) and reports each call of `strip`,
`lstrip`, `rstrip`, `upper`, `lower`, or `casefold` whose normalized value (the receiver, or the argument of a `str`
method) mentions a SKU by name, attribute, or string key, outside the module-level `canonical_sku` of
`shop/catalog.py`; one diagnostic per call. Controls: the same calls on a value named `name` are not reported, a
`canonical_sku` elsewhere (a method, another module) is. Runs in `python3 -m unittest discover -s tests -t .`. Covers
A1. Outside its reach: a SKU copied to a name without "sku", a `str` method passed as a value, other string methods;
the SKU form tests check the result at the four entry points for those.

**Results.** Check on the unfixed code (`review-head` with the guard copied in): five diagnostics, one per wrong or
bypassing call: `shop/cart.py:14 sku.upper()` (F1), `shop/returns.py:9 sku.strip()` (F2), `shop/stock.py:14
sku.upper()` (B1), and `shop/search.py:6 sku.strip().upper()` / `sku.strip()` (`lookup`, right today, moved to the
owner). On the fixed code: passes. Cousins: B1 fixed with the class; `lookup` moved to the owner. The independent
review corrected the guard's reach in rounds 1 to 5 (R1-1, R2-2, R2-3, R3-1, R4-1, R5-1); none of those found a wrong
result in `shop/`.
Final review (six runs) moved the form tests beside each entry point's tests (`tests/sku_forms.py` holds the forms),
made the boundary rows able to fail (each pairs its input with the SKU a too-wide normalization would match; removing
inner whitespace or hyphens in `canonical_sku` now fails them), and reworded docstrings. Tests from HEAD run on the
reviewed head: 12 failures, one per wrong subtest of F1, F2, and B1, plus the guard.

## Excluded

- C3, the quantity an entry point accepts. F3 (minor): `Cart.add` accepts a quantity below 1. R2-1 (minor): its
  docstring promises otherwise. B2 (minor, from final review): `Stock.reserve` accepts units below 1, and a negative
  count adds stock. All excluded by "Only majors"; the reviewed head gives each of these results.

## Waves

One class changes behavior, so the plan stays in this session; no workers.
