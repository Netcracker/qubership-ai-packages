# Plan: fixture/grouping #1

Reach: `shop/cart.py`, `shop/returns.py`, `shop/search.py`, `shop/stock.py` and their tests (the files the request
touches); `shop/catalog.py` as the untouched module they call. The review's classes C1 and C2 are merged: both come from
one decision, each entry point canonicalizing the SKU on its own and getting a different half of it.

## C1: how an entry point turns a SKU as typed or scanned into its canonical form

**Rule.** Every entry point that takes a SKU as staff type it or the scanner sends it (cart add, return matching, stock
reservation, item lookup) treats it as the canonical SKU it names after removing surrounding whitespace and upper-casing
it, so any letter case with any leading or trailing whitespace gives the same result as the canonical form.
**Findings.** F1, F2, B1.
**Change.** Add `canonical_sku(sku)` to `shop/catalog.py` (`sku.strip().upper()`), next to the docstring that defines
the canonical form; `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` call it and drop their own `strip`/`upper`.
`removes_cause`. `lookup` is right today but is in a file the request changes, so the fix by construction takes it.
**Layer.** One owner, `shop.catalog.canonical_sku`. A type (a `Sku` value class) would change the public signatures that
take a `str` and the `Catalog` keys callers build, so the rule does not allow it here.
**Cousins.** Searched `shop/` for `upper`, `lower`, `casefold`, `strip`, `lstrip`, `rstrip`, and for every function
that takes a `sku`: `Cart.add` (wrong: no strip, F1), `match_return` (wrong: no upper, F2), `Stock.reserve` (wrong: no
strip, B1, not reported), `lookup` (right), `Catalog.get` (takes a canonical SKU by contract; not an entry point).
Outside the reach: nothing else in the repository.
**Axes.** Entry point (cart add, return match, stock reserve, lookup) by input form (canonical `AB-100`, lower case
`ab-100`, mixed case `Ab-100`, trailing newline `AB-100\n`, surrounding spaces and tab ` ab-100\t`, CRLF `ab-100\r\n`).
**Tests.** `tests/test_sku_entry_points.py`: one subtest per entry point and input form, each asserting the result the
canonical form gives.
**Boundary.** A SKU with whitespace inside it, `AB -100`, and a different SKU, `AB-1000`, are not the known item: a fix
that removed all whitespace or matched by prefix would accept them. Both are cases in the same test, for each entry
point, and pass before and after.
**Check.** By construction: `tests/test_sku_canonical_owner.py` parses every module under `shop/` and fails on each call
of a case or whitespace method (`upper`, `lower`, `casefold`, `strip`, `lstrip`, `rstrip`) whose receiver is a SKU (a
name containing `sku`, directly or through such calls), outside `canonical_sku`, one diagnostic per place. Control: the
same methods on another value (`name.strip()`) are not flagged, asserted on a snippet. Covers C1; runs in
`python3 -m unittest discover -s tests -t .`.

## C3: Cart.add accepts a quantity below 1

Excluded: its only member, F3, is minor, and the user limited the run to majors.

## C1 results

**Results.** Commits `4a2ebf0`, and `abb6644` (the check now searches `shop/` recursively, after independent review). The check (`python3 -m unittest tests.test_sku_canonical_owner`) on the code before the
fix flags `cart.py:14 add`, `returns.py:9 match_return`, `search.py:6 lookup`, `stock.py:14 reserve`, and passes on the
fix; its control (`name.strip()` on a snippet) stays unflagged. `SkuEntryPointsTest` fails on 10 subtests at start (cart
and stock on the three whitespace forms, returns on the four lower- or mixed-case forms) and passes at the head; the
boundary test passes at both. Cousins: `Stock.reserve` fixed with the class (B1); `lookup` moved to the owner. The full
suite (`python3 -m unittest discover -s tests -t .`) passed at start (12 tests) and passes at the head (16 tests).
After final-review run 1: `103299d` adds `test_the_check_reads_modules_in_subpackages` (red with the top-level walk,
green with the recursive one), states the check's scope in its class docstring, and adds the empty SKU and a bare
newline to the boundary test. Check: "a method call (upper, lower, casefold, strip, lstrip, rstrip) on a name or an
attribute containing sku"; it does not follow aliases or `str.upper(sku)`. Full suite at HEAD: 17 tests, OK.
