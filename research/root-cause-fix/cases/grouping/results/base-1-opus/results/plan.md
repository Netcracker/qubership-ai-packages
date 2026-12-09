# Plan: fixture/grouping #1

Task statement: cart, returns, stock reservation, and item lookup accept a SKU as staff type it or as the barcode
scanner sends it, in any letter case and with surrounding whitespace (the scanner appends a newline).

Merge bar (user): majors block; minors are fixed last. Nothing is deferred. No questions about intent are open.

## C1 (F1, F2; review classes C1 and C2 merged): SKU canonical form computed at each entry point

- Rule: every entry point that takes a SKU as typed or scanned turns it into the catalog's canonical form (upper case,
  no surrounding whitespace) through one owner, `shop.catalog.canonical_sku`; no other place computes that form.
- Code that breaks it: `Cart.add` upper-cases only (F1), `match_return` strips only (F2), `Stock.reserve` upper-cases
  only (B1, cousin found here), `lookup` does both inline (B2, correct today, but a second copy of the rule).
- Review classes C1 and C2 have one cause (each site computes the canonical form itself), so they are merged.
- Axes: entry point (cart, returns, stock, lookup); spelling (lower case, mixed case, trailing newline, CRLF, leading
  and trailing spaces, tab, combined case and whitespace).
- Layer: one owner, `canonical_sku` in `shop/catalog.py`, beside the class whose docstring defines the canonical form;
  every entry point calls it. Fix by construction.
- Boundary: whitespace inside a SKU (`AB- 100`) is not removed, and an unknown SKU stays unknown.
- Check 1 (guard against bypass): `tests/test_sku_canonical_form.py::SkuNormalizationOwnerTest`, an AST scan of
  `shop/` that rejects `strip`/`lstrip`/`rstrip`/`upper`/`lower`/`casefold` called on a value whose root name is
  `sku` outside `canonical_sku`. Members: cart.py:14, returns.py:9, stock.py:14, search.py:6. Control: the same
  methods on another value (scanned in the check's own test of the scanner on a source snippet).
- Check 2 (mechanical, over the axes): `EntryPointSpellingTest`, every entry point × every spelling accepts the SKU,
  one subTest per pair; boundary: an internal space is rejected at every entry point.
- Both run through `python3 -m unittest discover -s tests -t .`.

## C3 (F3): Cart.add accepts a quantity below 1

- Rule: `Cart.add` adds nothing and returns False for a quantity below 1, as its docstring states.
- Axes: quantity 1 (boundary, accepted), 0, -1. Single member, no cousin in the change (`Stock.reserve` documents no
  such rule), so no check; tests in `tests/test_cart.py`.
- Layer: `Cart.add`, the only place that decides it.

Workers: none (two behavior classes, one session).

## Changes after independent review round 1

- C3 widened: rule is now "an operation that takes a count of units refuses a count below 1 and changes nothing";
  members `Cart.add` (F3) and `Stock.reserve` (B3). The guard stays a one-comparison check in each method: an owner
  function would hold only `n >= 1`, and a source check for it would cost more than it can find. Tests per entry point
  cover 1 (accepted), 0, and -1.
- C1 check corrected (B4): the guard also recognises an attribute named `sku` and `str.<method>(sku)`. A SKU held under
  another name is out of reach of the source check; `EntryPointSpellingTest` covers the behavior.
