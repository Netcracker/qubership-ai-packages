# Plan: fixture/grouping #1

Reach: the files the request touches (`shop/cart.py`, `shop/returns.py`, `shop/search.py`, `shop/stock.py`, their
tests) and the untouched callers of what it touches (none in the repository), plus `shop/catalog.py`, which the
request's code calls and whose docstring defines the canonical SKU.

## C1: how an entry point turns the SKU it is given into a canonical SKU

**Rule.** Every entry point that takes a SKU as staff type it or the scanner sends it (cart, returns, stock
reservation, item lookup) reduces it to the canonical form, upper case with surrounding whitespace removed, before it
compares or looks it up; inner characters are kept as they are.
**Findings.** F1, F2, B1.
**Change.** Add `canonical_sku(sku)` to `shop/catalog.py` (`sku.strip().upper()`), the one place that computes the
canonical form; `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` call it and lose their own `strip`/`upper`.
`removes_cause`. It edits `lookup`, which is right today, but `shop/search.py` is a file the request changes, so the
fix by construction is taken.
**Layer.** One owner, `shop.catalog.canonical_sku`. A type (a `Sku` value class) does not apply: the four entry points
take a plain `str` from their callers, and the task statement is that they accept the SKU as typed or scanned, so
requiring a constructed `Sku` would change their public signatures. `Catalog.get` is not the owner, because
`match_return` and `Stock.reserve` do not go through the catalog.
**Cousins.** Searched `shop/` for `strip`, `upper`, `lower`, `casefold` and for every function taking a `sku`:
`Cart.add` (F1, no strip), `match_return` (F2, no upper), `Stock.reserve` (B1, no strip, not reported), `lookup`
(right today). `Catalog.get` takes a canonical SKU by contract and decides nothing. Nothing outside the reach.
**Axes.** Entry point (cart, returns, stock, lookup) by input form (canonical `AB-100`; lower case `ab-100`; scanner
`AB-100\n`; spaces around ` AB-100 `; lower case and newline `ab-100\r\n`; tab `\tAB-100`).
**Tests.** The owner's table: `tests/test_catalog.py` `CanonicalSkuTest`, one subtest per input form. Each entry point,
beside its neighbors, on the forms it got wrong: `test_cart.py` `test_add_scanned_sku` (F1), `test_stock.py`
`test_reserve_scanned_sku` (B1), `test_returns.py` `test_match_lowercase_sku` (F2) and
`test_match_lowercase_scanned_sku`. The forms each entry point already handled keep their existing tests
(`test_add_lowercase_sku`, `test_reserve_lowercase_sku`, `test_match_scanned_sku`, `test_lookup_*`).
**Boundary.** The SKU's inner characters are not touched: `AB 100` and `AB100` match nothing when the catalog holds
`AB-100`. A wider fix that removed all whitespace or punctuation would conflate distinct SKUs. Controls, passing before and after:
`test_add_sku_with_an_inner_space_is_unknown`, `test_sku_without_its_hyphen_matches_nothing`, and
`CanonicalSkuTest.test_inner_characters_are_kept`.
**Check.** By construction: `tests/test_sku_canonical_owner.py` parses every module under `shop/` and fails on a call of
`strip`, `lstrip`, `rstrip`, `upper`, `lower`, `casefold`, `capitalize`, `title`, or `swapcase` (the last three
added in `a93739e`, F10) whose receiver names a SKU (an identifier containing
`sku`) outside `canonical_sku`, one diagnostic per place. Control: the same scan over a snippet that strips a product
name stays unflagged. Covers C1; runs in `python3 -m unittest discover -s tests -t .`.
**Results.** The check at `review-head` flags `shop/cart.py:14`, `shop/returns.py:9`, `shop/search.py:6` (twice, for
`strip` and `upper`), and `shop/stock.py:14`; after the fix it passes, and the control stays unflagged
(`results/check-before.txt`, `results/check-after.txt`). The new entry-point tests fail at `review-head` and pass after
the fix; `CanonicalSkuTest` cannot import there, since the owner is new (`results/tests-before.txt`). Cousins:
`Stock.reserve` (B1) and `lookup` fixed with the class.

## C2: quantity below 1 in `Cart.add` (F3)

Excluded by the user's limit ("Only majors"): its only member is minor. Not fixed.

## C3: wording of what this run added (F6, F7)

**Rule.** Every docstring and test name this run added says what the code does and what the check matches, and shows
the scanner newline as `\n`.
**Findings.** F6, F7.
**Places.** `shop/catalog.py` `canonical_sku` docstring (now raw, `b55d1e7`); `tests/test_sku_canonical_owner.py` test name (`b55d1e7`, then `d6dd9a4`). I
searched the other docstrings and test names this run added (`sku_normalizations`, `CanonicalSkuTest`, the entry-point
tests). They already say what the code does. The other `\n` literals in docstrings are in test code, not docstrings.
The message of commit `819d566` has the same broad wording, but that commit is already made and is left as it is.

C1 also gains F10, a fix to the check: before `a93739e`, `sku_normalizations` returned `[]` for `sku.capitalize()`,
`sku.title()`, and `sku.swapcase()`; after it, one diagnostic each. The control `sku.upper()` is flagged both times. The
check's result on `shop/` is unchanged by it. F11: `1212624` adds `test_a_case_or_whitespace_method_on_a_sku_is_flagged`,
which fails on `capitalize`, `title`, and `swapcase` with the six-method set and passes with nine. F12: `7c8b74c` adds
`test_a_receiver_naming_a_sku_in_any_form_is_flagged` (renamed `test_a_receiver_that_contains_a_sku_identifier_is_flagged` in `adae6d1`, F13, which adds a `sku[1:]` subtest that fails when the receiver walk is cut to the top node); it fails on `raw_SKU` when the name match is case-sensitive and
on `item.sku` when the attribute branch is removed.

C1 also gains F8 (tests only): `test_whitespace_alone_becomes_empty`, `test_add_whitespace_alone_is_unknown`, in
`b55d1e7`.
