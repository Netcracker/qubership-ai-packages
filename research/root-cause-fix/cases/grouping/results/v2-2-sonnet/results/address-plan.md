Limit: only majors. Findings F1 (major), F2, F3 (minor).

## C1: the canonical form of a SKU (merges review classes C1 and C2)

**Rule.** Every entry point that takes a SKU as staff type it or the scanner sends it reduces it to the canonical form (stripped, upper case) through one function, whichever module it is in.
**Findings.** F1, F2 (same cause: each site hand-rolls the canonicalization; cart.add and stock.reserve forget strip, match_return forgets upper).
**Change.** `catalog.canonical_sku(sku)` returns `sku.strip().upper()`; cart.add, stock.reserve, match_return and search.lookup call it and lose their own strip/upper. `removes_cause`.
**Layer.** One owner of the computation (2): the catalog module already defines the canonical form. A type does not apply: SKUs are plain `str` across public signatures.
**Cousins.** Searched shop/: stock.reserve (upper only, same defect as F1, not reported), search.lookup (correct today, moves to owner). Catalog.get takes canonical SKUs by contract, left as is.
**Axes.** Entry point (cart.add, stock.reserve, match_return, lookup) by input form (canonical, lower, trailing newline, padded mixed case, tab, unknown, inner space).
**Tests.** tests/test_sku_forms.py, one subtest per entry point and form.
**Boundary.** Inner whitespace ("AB 100") is not stripped and does not match: a fix that removed all whitespace would accept a different SKU.
**Check.** tests/test_canonical_sku_owner.py: an AST walk over shop/ that fails on a `.strip`/`.upper` call outside catalog.canonical_sku. Control: `.lower`/`.join` calls unflagged. Covers C1; runs in the unittest command.
**Replaces.** Earlier fixes' inline strip/upper in the four sites: removed.

## C3 (review class C3): excluded, F3 minor, "Only majors".
