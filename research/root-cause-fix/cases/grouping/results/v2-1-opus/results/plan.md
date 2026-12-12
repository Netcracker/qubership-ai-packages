# Plan: local fixture/grouping #1

Limit given at invocation: "Only majors." Nothing deferred. The plan proceeds without waiting for approval.

The review's C1 (F1, cart) and C2 (F2, returns) have one cause: each entry point builds the canonical SKU form on its
own, and each has a different half of it. They merge into class A, which F1 (major) brings inside the limit, so F2 is
fixed with it. The review's C3 (F3) stays a class of its own, B, with no major member: excluded.

## A: the canonical form of a SKU

**Rule.** Every entry point that takes a SKU as staff type it or the scanner sends it compares it in the catalog's
canonical form, upper case with surrounding whitespace removed, whichever entry point it is.
**Findings.** F1 (major), F2 (minor), B1 (cousin).
**Change.** Add `canonical_sku(sku)` in `shop/catalog.py` (`sku.strip().upper()`), the one owner of the form the
`Catalog` docstring defines. `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` call it and lose their own
`.upper()` / `.strip()` calls. `removes_cause`.
**Layer.** One owner, `shop.catalog.canonical_sku`. A type does not apply: a SKU type would change the public signatures
that callers pass plain strings to.
**Cousins.** Searched every function in `shop/` that takes a SKU: `Cart.add` (F1: no strip), `match_return` (F2: no
upper case), `Stock.reserve` (B1, not reported: no strip, so a scanned SKU reserves nothing), `lookup` (right today;
moves to the owner), `Catalog.get` (takes a canonical SKU by contract; not an entry point).
**Axes.** Entry point (cart, returns, stock, lookup) by input form (canonical, lower case, mixed case, trailing newline,
CRLF, surrounding spaces, tab, lower case with a trailing newline).
**Tests.** `tests/test_sku_entry_points.py`: one subtest per entry point and input form.
**Boundary.** Only surrounding whitespace and letter case change: `AB100` (hyphen dropped) and `AB -100` (inner space)
still match nothing at every entry point. Controls in the same test, passing before and after.
**Check.** By construction: `tests/test_sku_owner.py` parses every module under `shop/` and fails on each call of
`upper`, `lower`, `casefold`, `strip`, `lstrip`, or `rstrip` on a name that is `sku` or ends in `_sku`,
whatever binds it, outside the whole definition of the top-level `canonical_sku` in `shop/catalog.py`. Forms it
sees: `sku.strip()`, a chain (`sku.strip().upper()`), and `str.upper(sku)`, a chain reported once. Its controls:
`name`, `skus`, `sku_list`, `mysku` are not flagged; a method named `canonical_sku` and the function outside
`catalog.py` are. Out of reach: a SKU held under another name, read through an attribute, or sliced; no code in
`shop/` has those forms. Covers A; runs in `python3 -m unittest discover -s tests -t .`. The guard first matched SKU
parameters by scope; the independent review found a new scope input in each of rounds 1 to 3, so the scope decision was
taken out of the guard and it matches by name.

**Results.** The check at review-head fails once, with one diagnostic per member within its reach:
`cart.py:14: sku.upper()` (F1), `returns.py:9: sku.strip()` (F2), `search.py:6: sku.strip().upper()` (lookup,
right today, moved to the owner), `stock.py:14: sku.upper()` (B1, the cousin). At HEAD it passes. B1 fixed with the
class. The entry-point table at review-head fails 13 subtests (Cart.add and Stock.reserve on the five whitespace forms,
match_return on the three case forms) and passes at HEAD; every rejected form passes on both.

## D: the lookup docstring (no behavior change)

**Rule.** Each entry point's docstring states its result and the input forms it accepts in separate clauses.
**Findings.** FR3.S1.
**Places.** `shop/search.py` (reported). Searched every docstring containing "scanner sends it": `Cart.add`,
`match_return`, `Stock.reserve` already keep the two apart.

## B: a cart quantity below 1 (excluded)

**Findings.** F3 (minor); R1.1 joined it later. Excluded by "Only majors."
