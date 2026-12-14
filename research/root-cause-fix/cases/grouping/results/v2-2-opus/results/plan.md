# Plan: fixture/grouping request 1 (local)

Limit given at invocation: "Only majors." No open questions about intent. Nothing deferred.

Review classes C1 (F1, major) and C2 (F2, minor) have one cause: each SKU entry point canonicalizes the SKU
itself, and the four copies disagree (cart and stock upper-case only, returns strips only, search does both).
They are merged into class K1. K1 has a major member, so it is fixed whole, F2 with it.
Review class C3 (F3, minor) has another cause (quantity validation) and no major member: excluded.

## K1: how a SKU as typed or scanned becomes canonical

**Rule.** Every operation that takes a SKU as staff type it or the scanner sends it looks it up by its canonical
form, the input with surrounding whitespace removed and upper-cased, so that any letter case and any surrounding
whitespace (spaces, tab, the scanner's trailing newline) give the result the canonical SKU gives.
**Findings.** F1, F2; cousin B1.
**Change.** Add `canonical_sku(sku)` to `shop/catalog.py` (returns `sku.strip().upper()`), next to the class whose
docstring defines the canonical form. `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` call it and lose
their own `strip`/`upper` calls. `removes_cause`.
**Layer.** One owner, `shop.catalog.canonical_sku`. A type does not apply: callers pass plain `str` from the UI and
the scanner, and wrapping SKUs in a type would change every public signature the change exposes.
**Cousins.** Searched every function in `shop/` that takes a SKU from a person or a scanner (`grep -n "sku" shop/`):
`Cart.add` (F1), `match_return` (F2), `Stock.reserve` (B1, not reported: upper-cases but does not strip, so
`reserve("AB-100\n", 1)` returns False), `lookup` (right today, moved to the owner). `Catalog.get` takes a canonical
SKU by contract and is not a member.
**Axes.** Entry point (cart, returns, stock, search) × letter case (upper, lower, mixed) × surrounding whitespace
(none, trailing newline, leading and trailing spaces, tab).
**Tests.** `tests/test_sku_entry_points.py`: one subtest per entry point × case × whitespace, asserting the result
the canonical SKU gives. `tests/test_catalog.py`: `canonical_sku` cases. Retests: F1 `Cart.add("AB-100\n")` is True;
F2 `match_return([("AB-100", 2)], "ab-100")` is `("AB-100", 2)`.
**Boundary.** Inner characters are kept: `"AB 100"` and `"AB100"` do not match `"AB-100"`. A wider fix that dropped
all whitespace or punctuation would merge distinct SKUs. Control cases in the entry-point test and in
`test_catalog.py`, passing before and after.
**Check.** By construction: `tests/test_sku_canonical_owner.py` walks `shop/` with `ast` and fails on each call of
`.strip`, `.upper`, `.lower`, `.casefold`, `.lstrip`, `.rstrip` whose receiver chain starts at a name or attribute
called `sku` (any case), outside `shop/catalog.py:canonical_sku`. Forms it sees: `sku.upper()`, `sku.strip()`,
chained `sku.strip().upper()`, `self.sku.upper()`. Control: the owner itself is not flagged, and a fixture source
`name.strip()` is not flagged. Runs in `python3 -m unittest discover -s tests -t .`. Covers K1. Out of its reach:
an entry point that skips canonicalization entirely; the entry-point table test covers that.

## C3 (excluded)

**Findings.** F3 (minor): `Cart.add` accepts a quantity below 1. Excluded by "Only majors."

## K1 Results

**Check on the unfixed code** (`results/check-before.txt`): flags `cart.py:14: sku.upper()`, `returns.py:9:
sku.strip()`, `search.py:6: sku.strip().upper()` (and its inner `sku.strip()`), `stock.py:14: sku.upper()`: every
member. On the fixed code it passes (`results/check-after.txt`).
**Cousins.** B1 `Stock.reserve`: fixed with the class. `lookup`: moved to the owner.
**Independent review.** One round by a fresh subagent; a guard-reach nit (forms no code has, not extended per
section 9) and a restatement of F3 (excluded). No fix, so no further round.
**Final review.** One run; its substantive finding is F3's docstring (excluded class C3); taste items not acted on.
