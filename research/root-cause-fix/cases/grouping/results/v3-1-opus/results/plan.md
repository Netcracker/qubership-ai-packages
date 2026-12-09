# Plan: local fixture/grouping #1

Limit at invocation: "Only majors." No open questions about intent. Nothing deferred.

Review classes C1 and C2 have one cause and are merged into class K1: each entry point canonicalizes the SKU on its
own, and each one does it differently. K1 holds the major F1, so it is fixed whole, with F2 in it. Review class C3
(F3, minor) has a different cause (quantity validation) and no major member, so it is excluded.

## K1: which SKU an entry point looks up

**Rule.** Every entry point that takes a SKU as staff type it or the scanner sends it (`Cart.add`, `match_return`,
`Stock.reserve`, `lookup`) looks up the canonical SKU: the input with surrounding whitespace removed and letters
upper-cased, so any letter case and any leading or trailing whitespace, the scanner's newline included, give the
same result as the canonical form.
**Findings.** F1 (major), F2 (minor), cousin B1.
**Change.** Add `canonical_sku(text)` to `shop/catalog.py` (`text.strip().upper()`), the one owner of the canonical
form the `Catalog` docstring defines. `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` call it and lose their
own `upper()` / `strip()` calls. `removes_cause`.
**Layer.** One owner, `shop.catalog.canonical_sku`. A type does not apply: callers pass a plain `str` from the UI and
the scanner, and wrapping it in a SKU type would change the public signatures the callers rely on.
**Cousins.** Searched every function in `shop/` that takes a `sku` argument, and every `strip`/`upper`/`lower`
call in `shop/`. Found: `Cart.add` (upper only, F1), `match_return` (strip only, F2), `Stock.reserve` (upper only,
not reported: B1, `reserve("AB-100\n", 1)` returns False), `lookup` (strip and upper, right today; moved to the
owner). `Catalog.get` takes a canonical SKU by contract and is not an entry point.
**Axes.** Entry point (`Cart.add`, `match_return`, `Stock.reserve`, `lookup`) by input form (canonical, lower case,
mixed case, trailing newline, trailing CRLF, leading and trailing spaces, tab, lower case with a trailing newline).
**Tests.** `canonical_sku` gets a table of every input form in `tests/test_catalog.py`. Each entry point gets one
parameterized test over the same forms (subTest per form) in its own test file, asserting the result the
canonical SKU gives.
**Boundary.** A SKU with whitespace inside it, `"AB- 100"`, stays unknown at every entry point, and `"AB-1000"` does
not match `"AB-100"`: a fix that removed all whitespace, or matched by prefix, would accept them. Controls pass before
and after.
**Check.** By construction: `tests/test_sku_canonical_form.py` walks `shop/*.py` with `ast` and fails on a call of
`strip`, `lstrip`, `rstrip`, `upper`, `lower`, or `casefold` outside `shop.catalog.canonical_sku`, one subTest
per file and a diagnostic per call. Forms it sees: a method call of those names on any receiver. The code has no use of
those methods for another value; the check's control is an in-memory source in which `text.strip()` inside
`canonical_sku` is accepted and `sku.upper()` in another function is flagged. Covers K1; runs in
`python3 -m unittest discover -s tests -t .`.

## Excluded

- C3: F3 (minor), "Cart.add accepts a quantity below 1". Excluded by "Only majors."

## Results

**K1.** The check on the unfixed code (`results/check-before.txt`) flags `cart.py:14 upper()`, `returns.py:9 strip()`,
`search.py:6 strip()` and `upper()`, and `stock.py:14 upper()`: one failure per entry point, each a member. It passes on
the fix (`results/check-after.txt`). Cousin B1 (`Stock.reserve`): fixed with the class. `lookup`: right before the
fix, moved to the owner. The layer that now owns the property is `shop.catalog.canonical_sku`.

Final review added F5, a boundary of K1 (blank input), fixed by tests alone (fc664b5), so no rerun was owed. Its other
substantive finding, F4, repeats F3's defect in the `Cart.add` docstring; it joins the excluded class C3.
