# Plan: fixture/grouping request 1

Start: `4760bdbf555426b16f6132a3bb1c7709a8befcc1`. Reach: the files the request touches (`shop/cart.py`,
`shop/returns.py`, `shop/search.py`, `shop/stock.py`, their tests) and the untouched callers of what they touch (none
in the repository; `shop/catalog.py` is called by them). Earlier fixes: none (no earlier run; no source names one).

Grouping: the review puts F1 (C1) and F2 (C2) in separate classes. Both come from one faulty decision: each entry point
turns the SKU it is given into the canonical form on its own, and each does part of it (`Cart.add` and `Stock.reserve`
only upper-case, `match_return` only strips, `lookup` does both). One owner of that conversion resolves both, so they
are merged into C1. F1 is major, so C1 is fixed whole under the limit "only majors", F2 with it.

## C1: how an entry point turns a SKU as typed or scanned into the canonical form

**Rule.** Every entry point that takes a SKU as staff type it or the scanner sends it (`Cart.add`, `match_return`,
`Stock.reserve`, `lookup`) treats it as the canonical SKU it names: leading and trailing whitespace removed and letters
upper-cased, so `"ab-100"`, `"AB-100\n"`, and `" Ab-100\t"` all mean `AB-100`.
**Findings.** F1, F2, B1.
**Change.** Add `canonical_sku(sku)` to `shop/catalog.py`, returning `sku.strip().upper()`, beside the `Catalog`
docstring that defines the canonical form. `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` call it and lose
their own `strip`/`upper` calls. `removes_cause`. The fix by construction edits `lookup`, which is right today; it is in
a file the request changes, so the fix by construction is taken without asking.
**Layer.** One owner, `shop.catalog.canonical_sku`. A type does not apply: a `Sku` value type would change the public
signatures of the four entry points, which take a `str` from their callers. No shared helper existed before.
**Cousins.** Searched `shop/` for `strip`, `upper`, `lower`, `casefold`, and every parameter named `sku`:
`Cart.add` (F1, wrong: keeps whitespace), `match_return` (F2, wrong: keeps case), `Stock.reserve` (B1, not reported,
wrong: keeps whitespace), `lookup` (right today), `Catalog.get` (takes a canonical SKU by contract; not an entry point
for typed input). Outside the reach: nothing else in the repository.
**Axes.** Entry point (`Cart.add`, `match_return`, `Stock.reserve`, `lookup`) by input form (canonical, lower case,
mixed case, trailing newline, surrounding spaces and tab, lower case with a trailing newline).
**Tests.** `tests/test_catalog.py`: `canonical_sku` per input form. `tests/test_cart.py`, `tests/test_returns.py`,
`tests/test_stock.py`, `tests/test_search.py`: one table-driven test per entry point, a `subTest` per input form.
**Boundary.** Whitespace inside the SKU is kept: `"AB-1 00"` and `"ab-\n100"` name no item, and neither does an empty
SKU or a scan of only a newline. A wider fix that removed all whitespace would match the first two to `AB-100`. Control
cases `NOT_A_KNOWN_SKU` in each entry point's tests (added in commit `5f21afe` after final-review). A mutation of
`canonical_sku` that removes all whitespace fails the 8 inner-whitespace subtests and the `canonical_sku` control, 9 in
all (`results/mutation-remove-all-whitespace.txt`); the `""` and `"\n"` cases pin the invalid partitions and do not
detect that mutation.
**Check.** `tests/test_sku_normalization_guard.py`: walks the modules of `shop/` with `ast` and reports each call of
`strip`, `lstrip`, `rstrip`, `upper`, `lower`, or `casefold` where the name at the root of its receiver (through
calls, attributes, and subscripts) contains `sku` in any letter case, outside `canonical_sku`, one diagnostic per place. Out of its reach, and named in its docstring: a SKU copied to
another name first, an attribute such as `self.sku`, `str.upper(sku)`, a receiver with no name at its root such as
`(sku or "").strip()`, code in any function named `canonical_sku`, and a raw SKU passed on without normalization. The
entry-point tests catch a wrong result at those places, not a second copy that gives the right one. Its control: a snippet that strips a name with no `sku` in it
(`label.strip()`) is not reported. A place that passes a raw SKU on without normalizing it at all is out of the check's
reach (a source pattern cannot tell a raw SKU from a canonical one); it is shown by the per-entry-point tests. Covers
C1; runs in `python3 -m unittest discover -s tests -t .`.
**Results.** Commit `a539df0`. The check on the code before the fix (`results/check-before.txt`) reports five calls:
`shop/cart.py:14` upper, `shop/returns.py:9` strip, `shop/search.py:6` strip and upper, `shop/stock.py:14` upper; its
three control cases pass. After the fix it reports none (`results/check-after.txt`). Before the fix the new entry-point
tests fail exactly on the members: `Cart.add` and `Stock.reserve` on the three forms with whitespace, `match_return`
on the three forms in lower or mixed case; `lookup` passes every form (right today). After: the whole suite, 24 tests,
passes. Cousins: `Stock.reserve` (B1) fixed with the class; `lookup` moved to the owner.

Follow-up commit `5f21afe` (final-review run 1, S2–S5): control cases `NOT_A_KNOWN_SKU` at all four entry points and in
`canonical_sku`'s tests; the guard's docstrings state its criterion and its blind spots; "owner" renamed. Tests and
docstrings only; no change in `shop/`.

Follow-up commits `c7aff8c` and `1b15925` (final-review run 2, N2–N4): the guard walks subscripts to the root name, so
`skus[0].upper()` is reported; new guard cases for an indexed SKU and for `self.sku` (not reported, as documented). The
check run on the code before the fix (`results/check-before.txt`, guard at HEAD) still reports the same five calls, and
none after.

Follow-up commits `6c05791` (independent review round 2) and `9a7205a` (final-review run 3): the docstring lists the blind
spots above and states the rule once; `test_ignores_a_sku_that_is_not_at_the_root_of_the_receiver` pins that only the
root name counts (it fails on a guard that matches a "sku" name anywhere in the receiver).

Follow-up commit `af343df` (final-review run 4): the rule names calls and letter case; `test_reports_a_sku_name_in_upper_case`
fails on a guard that drops `.lower()`.

Follow-up commit `bc40f9b` (final-review run 5): `test_reports_a_sku_returned_by_a_function` pins the walk through a call
whose callee is a name; it fails on a guard that follows only method calls.
