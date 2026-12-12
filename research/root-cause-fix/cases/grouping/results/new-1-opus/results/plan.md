# Plan: local fixture/grouping #1

Limit given at invocation: "Only majors." Nothing deferred. Plan proceeds without waiting for approval.

The review's C1 (F1, cart) and C2 (F2, returns) have one cause: each entry point decides the canonical SKU form on its
own, and each got a different half of it. They merge into class A. The review's C3 (F3) stays a class of its own, B.

## A: the canonical form of a SKU

**Rule.** Every entry point that takes a SKU as staff type it or the scanner sends it compares it in the catalog's
canonical form, upper case with surrounding whitespace removed, whichever entry point it is.
**Findings.** F1 (major), F2 (minor), B1 (cousin).
**Change.** Add `canonical_sku(sku)` in `shop/catalog.py` (`sku.strip().upper()`), the one owner of the form the
`Catalog` docstring defines. `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` call it and lose their own
`.upper()` / `.strip()` calls. `removes_cause`.
**Layer.** One owner, `shop.catalog.canonical_sku`. A type does not apply: the package runs no type checker, and a SKU
type would change the public signatures callers pass plain strings to.
**Cousins.** Searched every function in `shop/` that takes a SKU: `Cart.add` (F1: no strip), `match_return` (F2: no
upper case), `Stock.reserve` (B1, not reported: no strip, so a scanned SKU reserves nothing), `lookup` (right today;
moves to the owner), `Catalog.get` (takes a canonical SKU by contract; not an entry point).
**Axes.** Entry point (cart, returns, stock, lookup) by input form (canonical, lower case, trailing newline, surrounding
spaces, mixed case with a trailing newline).
**Tests.** `tests/test_sku_entry_points.py`: one subtest per entry point and input form.
**Boundary.** Only surrounding whitespace and letter case change: `AB100` (hyphen dropped) and `AB -100` (inner space)
still match nothing, at every entry point. Controls in the same test.
**Check.** By construction: `tests/test_sku_owner.py` parses `shop/` and fails on each call of a case or whitespace
method (`upper`, `lower`, `casefold`, `strip`, `lstrip`, `rstrip`) on a SKU parameter outside `canonical_sku`. Its
control: the same method on a value that is not a SKU is not flagged (a self-test over a source string). Out of reach: a
SKU normalized after it is bound to another name, or one that is never normalized at all; the behavior test covers the
four entry points that exist. Covers A; runs in `python3 -m unittest discover -s tests -t .`.

**Results.** The check at review-head fails on every member within its reach, one diagnostic per call site:
`shop/cart.py:14 add` (F1), `shop/returns.py:9 match_return` (F2), `shop/stock.py:14 reserve` (B1), and
`shop/search.py:6 lookup` (twice, `strip` and `upper`; right today, moved to the owner). At HEAD it passes. Cousins:
B1 fixed with the class; `lookup` moved to the owner. The behavior table at review-head fails 8 subtests (cart: newline,
spaces, CRLF; returns: lower case, CRLF; stock: newline, spaces, CRLF). The independent review and final-review widened
the guard's reach (`str.<method>(sku)`, lambdas, positional-only parameters, subpackages, the owner pinned to its
top-level function in `shop/catalog.py`) and made its docstring state that reach exactly.

## B: a cart quantity below 1 (excluded)

**Findings.** F3 (minor); later R2.1 and R5.2 joined it. Excluded by "Only majors".
