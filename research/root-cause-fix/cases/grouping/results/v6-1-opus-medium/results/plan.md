# Plan: fixture/grouping request 1

Reach: `shop/cart.py`, `shop/returns.py`, `shop/search.py`, `shop/stock.py` and their tests (the files the request
touches); `shop/catalog.py`, whose `Catalog` the request's code calls.

The review's own classes C1 and C2 are merged here: both come from one faulty decision, every entry point turning a SKU
into its canonical form by its own expression. Review class C3 is K2.

## K1: which SKU an entry point looks up

**Rule.** Every entry point that takes a SKU as staff type it or the scanner sends it (cart, returns, stock
reservation, lookup) compares the catalog's canonical form of it: surrounding whitespace removed and letters upper-cased,
whatever the input's case and its leading or trailing whitespace.
**Findings.** F1, F2, B1.
**Change.** Add `canonical_sku(sku)` in `shop/catalog.py`, beside the `Catalog` docstring that defines the canonical
form: `sku.strip().upper()`. `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` call it and lose their own
expressions. `removes_cause`. `lookup` is right today, but it is in a file the request changes, so it takes the fix by
construction (address-review step 3).
**Layer.** One owner, `shop.catalog.canonical_sku`. A type does not apply: callers pass plain `str`, and a SKU type
would change the public signatures of all four entry points and of `Catalog.get`. Making `Catalog.get` canonicalize
would not cover `match_return` and `Stock.reserve`, which do not use the catalog.
**Cousins.** Searched `shop/` for `.upper(`, `.lower(`, `.strip(`, `.rstrip(`, `.lstrip(`, `.casefold(` and for every
parameter named `sku`: `Cart.add` (no strip: F1), `match_return` (no upper: F2), `Stock.reserve` (no strip: B1, not
reported), `lookup` (right). `Catalog.get` takes a canonical SKU by contract and decides nothing. Nothing outside the
reach.
**Axes.** Entry point (cart, returns, stock, lookup) by letter case (upper, lower, mixed) by surrounding whitespace
(none, trailing `\n` from the scanner, trailing `\r\n`, leading and trailing spaces and tabs).
**Tests.** `tests/test_sku_input.py`: for each entry point, one subtest per combination of case and whitespace,
named by the input's repr.
**Boundary.** A SKU that differs from a catalog SKU inside it (`"AB 100"`, `"AB100"`, `"AB-10"`) still matches nothing:
a wider fix that removed all whitespace or punctuation would merge distinct SKUs. Control cases in the same file.
**Check.** By construction: `tests/test_sku_owner.py` parses every module of `shop/` with `ast` and fails on a call of
`strip`, `lstrip`, `rstrip`, `upper`, `lower`, or `casefold` whose receiver chain starts at a name containing `sku`,
outside `canonical_sku`; one subtest per place, named `file:line`. It matches only a receiver named for a SKU, which
every member found has. Its control: the same calls on a name not about a SKU (`name.strip().upper()`) stay unflagged,
asserted on an inline source. Covers K1; runs in `python3 -m unittest discover -s tests -t .`.

**Results.** The check on `3bfd257` fails with one subtest per place: `shop/cart.py:14`, `shop/returns.py:9`,
`shop/search.py:6`, `shop/stock.py:14` (`results/check-before.txt`); on `f4775c6` it passes, and its control stays
unflagged (`results/check-after.txt`). `tests/test_sku_input.py` on `3bfd257`: 15 subtests fail (cart and stock on
every input with surrounding whitespace, returns on every input with a lower-case letter), every control passes; on
`f4775c6` all pass. Cousins: `Stock.reserve` (B1) fixed with the class; `lookup` moved to the owner.

## K2: the quantity `Cart.add` accepts

**Rule.** `Cart.add` adds nothing and returns False for a quantity below 1.
**Findings.** F3. Excluded by the user's limit ("Only majors"); no major member.

## K3: the docstring of `canonical_sku`

**Rule.** Every docstring that shows a SKU the scanner sends shows its newline as the escape `\n`, not as a line break.
**Findings.** R1-1.
**Places.** `shop/catalog.py` `canonical_sku` (now a raw docstring). Searched `shop/` and `tests/` docstrings for `\n`
inside a non-raw docstring: no other.

## K4: the docstring of the owner check

**Rule.** The docstring of `sku_normalizations` states the criterion the check applies, not a broader concept.
**Findings.** FR1-1.
**Places.** `tests/test_sku_owner.py` `sku_normalizations`. The same broader claim is in the message of `f4775c6`, which
this run does not rewrite. No other copy.

K1 also gains FR1-2: `""` and `"\n"` join `OTHER_SKUS` as boundary inputs, green before and after the fix.

K1 also gains FR4-1 (final-review run 4): the owner check's control test now calls every method in
`NORMALIZING_METHODS` outside the owner, and its docstring names the constant instead of copying it. Shown by a mutant
run that removes each method in turn from `NORMALIZING_METHODS` and runs the control test: before `ec6e7cf`, `strip`,
`lstrip`, `rstrip`, and `casefold` survive (OK) and `upper`, `lower` fail; after it, all six fail. This fix to a test
this run added gets no review round (address-review steps 5 and 6).
