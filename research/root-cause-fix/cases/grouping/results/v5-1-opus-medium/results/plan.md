# Plan: fixture/grouping#1

Start `6fa0a82` (`review-head`), 2026-12-08. Limit: only majors. C1 has the major F1, so it is fixed whole,
including the minor F2 and the cousin B1. C2 (F3) has no major member and is excluded.

## C1: how an entry point turns the SKU it is given into the canonical SKU

**Rule.** Every entry point that takes a SKU as staff type it or the scanner sends it (cart, returns, stock
reservation, item lookup) maps it to the canonical form the catalog stores: surrounding whitespace removed, newline
included, and letters in upper case. Whitespace inside the SKU and its other characters stay as they are.
**Findings.** F1, F2, B1.
**Change.** Add `canonical_sku(sku)` to `shop/catalog.py`, which returns `sku.strip().upper()`. `Cart.add`,
`match_return`, `Stock.reserve` and `lookup` call it and stop computing the form themselves. `removes_cause`.
The fix by construction also edits `lookup`, which is right today, but `shop/search.py` is a file the request
changes, so the skill takes the fix by construction without asking.
**Layer.** One owner, `shop.catalog.canonical_sku`, next to the `Catalog` docstring that defines the canonical form.
A type does not apply: making a `Sku` type would change the public signatures, which take a `str`, and callers
outside the reach depend on them. `Catalog.get` cannot be the owner because returns and stock do not use the
catalog.
**Cousins.** Searched `shop/` for `.strip`, `.upper`, `.lower`, `.casefold`, and every parameter named `sku`:
`Cart.add` (upper only, wrong: F1), `match_return` (strip only, wrong: F2), `Stock.reserve` (upper only, wrong:
B1, not reported), `lookup` (strip and upper, right today). `Catalog.get` takes a SKU that is already canonical, so
it does not compute the form. Nothing outside `shop/` computes it.
**Axes.** Entry point (cart, returns, stock, lookup) × letter case (upper, lower, mixed) × surrounding whitespace
(none, `\n`, `\r\n`, spaces, tab plus newline).
**Tests.** `tests/test_catalog.py` `CanonicalSkuTest`: one subTest per form of case and whitespace, which covers the
case × whitespace axes at the owner. Then one test per entry point with `" ab-100\n"` (lower case plus whitespace on
both sides), which shows that each entry point goes through the owner: `test_cart.py`, `test_returns.py`,
`test_stock.py`, `test_search.py`. The check below keeps entry points from going around the owner.
**Boundary.** Whitespace inside a SKU is kept: `canonical_sku("ab 100")` is `"AB 100"`, and `lookup` of
`"AB 100\n"` finds nothing. A wider fix that removed every whitespace character or punctuation would merge distinct
SKUs. `"ab-1000"` stays a separate SKU, `"AB-1000"`.
**Check.** `tests/test_sku_owner.py` parses every module under `shop/` with `ast`. It fails on any call to
`strip`/`lstrip`/`rstrip`/`upper`/`lower`/`casefold` whose receiver is rooted at a name containing `sku`, unless
the call is inside `canonical_sku`. Its control is a test showing that the same call on another value (`name.strip()`)
is not flagged. It covers C1 and runs in `python3 -m unittest discover -s tests -t .`.
**Results.** Commit `dd9c474`. Before the fix the check flags `cart.py:14 sku.upper()`, `returns.py:9 sku.strip()`,
`search.py:6 sku.strip()` and `sku.upper()`, and `stock.py:14 sku.upper()` (`results/check-before.txt`). After the fix
it passes (`results/check-after.txt`). The entry-point tests fail at start for cart, returns and stock, and pass for
search, which was right. `CanonicalSkuTest` fails at start on the import, because the owner is new
(`results/tests-before.txt`). Cousins: `Stock.reserve` (B1) fixed with the class; `lookup` moved to the owner.
Suite: 12 tests OK at start, 21 tests OK at `dd9c474`.
After final review, run 1 (commit `6967106`): the check also reads subpackages (`rglob`) and the form
`str.upper(sku)`, and its docstring states what it matches. It does not follow a SKU assigned to a name without
"sku" in it, and no member has that form. Rerun on the unfixed `shop/` from `review-head`, it flags the same five
calls; on HEAD it passes (both files in `results/`). `test_add_whitespace_only_sku` covers the boundary of a SKU
that is all whitespace. Suite: 23 tests OK at `6967106`.

## C2: a quantity below 1 (excluded)

**Rule.** Every entry point that takes a quantity (`Cart.add`, `Stock.reserve`) refuses one below 1 and changes
nothing.
**Findings.** F3 and B2, both minor and both excluded by the limit "only majors". The search covered every parameter
that takes a quantity or a unit count under `shop/`.
