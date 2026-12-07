# Plan: local fixture/grouping #1

Limit given at invocation: "Only majors." Nothing deferred. No open questions about intent.

The review's classes C1 (cart, F1) and C2 (returns, F2) have one cause: each entry point turns a SKU as typed or
scanned into the canonical form on its own, and two of them do it wrong. They are merged into C1 below. C1 has a major
member (F1), so it is fixed whole, F2 with it. The review's C3 (F3, minor) has no major member and is excluded.

## C1: which SKU an entry point looks up for a SKU as staff type it or the scanner sends it

**Rule.** Every entry point that takes a SKU as staff type it or the scanner sends it (cart, returns, stock
reservation, item lookup) looks up its canonical form: upper case, with surrounding whitespace removed and inner
characters unchanged.
**Findings.** F1, F2, B1 (cousin, `Stock.reserve`).
**Change.** Add `canonical_sku(sku)` to `shop/catalog.py`, returning `sku.strip().upper()`. `Cart.add`,
`match_return`, `Stock.reserve`, and `lookup` call it and lose their own `upper()` and `strip()` calls.
`removes_cause` for cart, returns, and stock; `moves` for `lookup`, which computed it right.
**Layer.** One owner, `shop.catalog.canonical_sku`, next to the `Catalog` docstring that defines the canonical form. A
type does not apply: every entry point is public and takes a plain `str` from its callers, and a SKU type would change
those signatures.
**Cousins.** Searched every function in `shop/` that takes a SKU from a person or the scanner: `Cart.add` (F1, no
strip), `match_return` (F2, no upper), `Stock.reserve` (B1, not reported: no strip, so `"AB-100\n"` reserves nothing),
`lookup` (right today). `Catalog.get` takes a canonical SKU by contract and is not a cousin.
**Axes.** Entry point (cart, returns, stock, lookup) by input form (canonical, lower case, trailing newline, CRLF,
surrounding spaces and tab, lower case with trailing newline).
**Tests.** `tests/test_catalog.py` `CanonicalSkuTest`: one subtest per input form, plus inner whitespace kept.
`tests/test_cart.py`, `tests/test_returns.py`, `tests/test_stock.py`: one subtest per input form through each entry
point. `lookup` keeps its existing tests (lower case, scanned); its behavior does not change.
**Boundary.** Whitespace inside a SKU is kept: `"AB -100"` is not `"AB-100"`, and `Cart.add("AB -100")` returns False
with `"AB-100"` in the catalog. A fix that removed all whitespace would accept it. Control in `CanonicalSkuTest` and
`CartTest`.
**Check.** By construction: `tests/test_sku_canonical_form.py` parses every module under `shop/` with `ast` and fails
on a call of `upper`, `lower`, `casefold`, `strip`, `lstrip`, or `rstrip` whose receiver is, or starts from, a name
containing `sku`, outside `canonical_sku`. Forms it sees: a method call on such a name, directly or in a chain
(`sku.strip().upper()`). Forms it does not see: `str.upper(sku)`, or a SKU held in a variable whose name lacks `sku`;
no code in the change has either. Its control, a self-test on a snippet where `name.strip()` is left unflagged and
`sku.strip()` is flagged. Covers C1; runs in `python3 -m unittest discover -s tests -t .`. Adding a test was approved
by the user.

## Excluded

- F3 (minor, review class C3): `Cart.add` accepts a quantity below 1. Excluded by "Only majors."

## C1 results

**Check output.** On the unfixed code, the check flags `shop/cart.py:14`, `shop/returns.py:9`, `shop/search.py:6`,
and `shop/stock.py:14`, which are all four members (`results/check-before.txt`). On the fixed code it passes
(`results/check-after.txt`).
**Cousins.** `Stock.reserve` (B1) is fixed with the class. `lookup` was already right and is moved to the owner.
**Independent review, round 1.** R1: the lookup table test is added. R2: the guard's docstring now names the forms the
check sees and the ones it misses (an attribute such as `self.sku`, a SKU under another name, `str.upper(sku)`). No
code within the change uses those forms. Neither fix changes behavior.
**Final review, run 1.** S1 and S3 extend C1's tests: a tab at every entry point, and an empty or whitespace-only SKU.
S2 is a class of one with no behavior change: `lookup` returning None for an unknown SKU gets a test. All three
change tests only, so final-review runs once.
